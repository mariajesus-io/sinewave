import React, { useEffect, useState } from "react";
import { api, setTokens, getTokens } from "./services/api";
import InventoryPage from "./pages/InventoryPage";
import TransfersPage from "./pages/TransfersPage";
import SoundShopPage from "./pages/SoundShopPage";
import LoginPage from "./pages/LoginPage";
export default function App() {
  const [user, setUser] = useState(null),
    [tab, setTab] = useState("productos");
  const [error, setError] = useState(""),
    [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false);
  const [products, setProducts] = useState([]),
    [options, setOptions] = useState({ categorias: [], marcas: [] });
  const [search, setSearch] = useState(""),
    [editing, setEditing] = useState(null);
  const [incoming, setIncoming] = useState([]),
    [outgoing, setOutgoing] = useState([]),
    [catalog, setCatalog] = useState([]);
  const [remoteQuery, setRemoteQuery] = useState(""),
    [requestForm, setRequestForm] = useState(null);
  const [credentials, setCredentials] = useState({
    username: "",
    password: "",
  });
  useEffect(() => {
    const expired = () => {
      setUser(null);
      setError("Tu sesión venció. Inicia sesión nuevamente.");
      setMessage("");
    };
    window.addEventListener("session-expired", expired);
    return () => window.removeEventListener("session-expired", expired);
  }, []);
  async function run(action, text = "") {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await action();
      if (text) setMessage(text);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  const loadProducts = async () => setProducts(await api("/productos/"));
  async function loadTransfers() {
    const [a, b] = await Promise.all([
      api("/traspasos/entrantes/"),
      api("/traspasos/salientes/"),
    ]);
    setIncoming(a);
    setOutgoing(b);
  }
  async function login(e) {
    e.preventDefault();
    await run(async () => {
      setTokens(
        await api("/auth/login/", { method: "POST", body: credentials }),
      );
      const me = await api("/auth/me/");
      setUser(me);
      setCredentials({ username: "", password: "" });
      setOptions(await api("/opciones/"));
      await loadProducts();
    });
  }
  async function logout() {
    await run(async () => {
      try {
        await api("/auth/logout/", {
          method: "POST",
          body: { refresh: getTokens()?.refresh },
        });
      } finally {
        setTokens(null);
        setUser(null);
        setEditing(null);
      }
    });
  }
  async function saveProduct(e) {
    e.preventDefault();
    await run(async () => {
      const body = {
        ...editing,
        categoria: Number(editing.categoria),
        marca: editing.marca ? Number(editing.marca) : null,
        precio: Number(editing.precio),
        stock: Number(editing.stock),
      };
      await api(editing.id ? `/productos/${editing.id}/` : "/productos/", {
        method: editing.id ? "PUT" : "POST",
        body,
      });
      setEditing(null);
      await loadProducts();
    }, "Producto guardado.");
  }
  async function switchTab(next) {
    setTab(next);
    setEditing(null);
    setError("");
    setMessage("");
    if (next === "traspasos") await run(loadTransfers);
    if (next === "productos") await run(loadProducts);
  }
  async function transferAction(type, id, action) {
    await run(async () => {
      await api(`/traspasos/${type}/${id}/${action}/`, {
        method: "POST",
        body: {},
      });
      await loadTransfers();
      await loadProducts();
    }, "Operación registrada.");
  }
  const filtered = products.filter((p) =>
    `${p.nombre} ${p.sku}`
      .toLocaleLowerCase()
      .includes(search.toLocaleLowerCase()),
  );
  return (
    <div className="app">
      <header>
        <a className="brand" href="/gestion/">
          <span className="wave">≋</span>
          <span>
            SINEWAVE<small>MUSIC PRO · GESTIÓN</small>
          </span>
        </a>
        <div className="header-right">
          <a href="/">Ver tienda ↗</a>
          {user && (
            <>
              <span>{user.username}</span>
              <button className="outline" disabled={busy} onClick={logout}>
                Cerrar sesión
              </button>
            </>
          )}
        </div>
      </header>
      {!user ? (
        <LoginPage {...{ credentials, setCredentials, error, busy, login }} />
      ) : (
        <main>
          <div className="page-title">
            <div>
              <p className="eyebrow">{user.sucursal}</p>
              <h1>Centro de gestión</h1>
              <p>Catálogo, inventario y conexión entre sucursales.</p>
            </div>
            <span className="connected">● Sesión activa</span>
          </div>
          <nav aria-label="Secciones de gestión">
            {[
              ["productos", "Inventario"],
              ["traspasos", "Traspasos"],
              ["soundshop", "SoundShop CL"],
            ].map(([key, label]) => (
              <button
                key={key}
                disabled={busy}
                aria-current={tab === key ? "page" : undefined}
                className={tab === key ? "selected" : ""}
                onClick={() => switchTab(key)}
              >
                {label}
              </button>
            ))}
          </nav>
          <div aria-live="polite">
            {error && (
              <div role="alert" className="notice error">
                {error}
              </div>
            )}
            {message && <div className="notice success">{message}</div>}
            {busy && <p className="loading">Procesando…</p>}
          </div>
          {tab === "productos" && (
            <InventoryPage
              {...{
                products,
                options,
                search,
                setSearch,
                filtered,
                setEditing,
                run,
                loadProducts,
                busy,
              }}
            />
          )}
          {tab === "traspasos" && (
            <TransfersPage
              {...{
                incoming,
                outgoing,
                busy,
                transferAction,
                run,
                loadTransfers,
              }}
            />
          )}
          {tab === "soundshop" && (
            <SoundShopPage
              {...{
                catalog,
                remoteQuery,
                setRemoteQuery,
                run,
                setCatalog,
                busy,
                setRequestForm,
              }}
            />
          )}
          {editing && (
            <div className="modal-backdrop">
              <section
                className="card modal"
                role="dialog"
                aria-modal="true"
                aria-labelledby="product-title"
              >
                <div className="toolbar">
                  <h2 id="product-title">
                    {editing.id ? "Detalle del producto" : "Nuevo producto"}
                  </h2>
                  <button
                    className="outline"
                    disabled={busy}
                    onClick={() => setEditing(null)}
                  >
                    Cerrar
                  </button>
                </div>
                <form onSubmit={saveProduct}>
                  <div className="form-grid">
                    {[
                      ["sku", "SKU", "text"],
                      ["nombre", "Nombre", "text"],
                      ["precio", "Precio en CLP", "number"],
                      ["stock", "Stock", "number"],
                    ].map(([name, label, type]) => (
                      <label key={name}>
                        {label}
                        <input
                          type={type}
                          min={type === "number" ? 0 : undefined}
                          step={type === "number" ? 1 : undefined}
                          maxLength={
                            name === "sku"
                              ? 30
                              : name === "nombre"
                                ? 150
                                : undefined
                          }
                          required
                          value={editing[name]}
                          onChange={(e) =>
                            setEditing({ ...editing, [name]: e.target.value })
                          }
                        />
                      </label>
                    ))}
                    <label>
                      Categoría
                      <select
                        required
                        value={editing.categoria}
                        onChange={(e) =>
                          setEditing({ ...editing, categoria: e.target.value })
                        }
                      >
                        <option value="">Selecciona…</option>
                        {options.categorias.map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.nombre}
                          </option>
                        ))}
                      </select>
                    </label>
                    <label>
                      Marca
                      <select
                        value={editing.marca || ""}
                        onChange={(e) =>
                          setEditing({ ...editing, marca: e.target.value })
                        }
                      >
                        <option value="">Sin marca</option>
                        {options.marcas.map((m) => (
                          <option key={m.id} value={m.id}>
                            {m.nombre}
                          </option>
                        ))}
                      </select>
                    </label>
                  </div>
                  <label>
                    Descripción
                    <textarea
                      value={editing.descripcion}
                      onChange={(e) =>
                        setEditing({ ...editing, descripcion: e.target.value })
                      }
                    />
                  </label>
                  <div className="checks">
                    {[
                      ["activo", "Activo"],
                      ["destacado", "Destacado"],
                    ].map(([name, label]) => (
                      <label key={name}>
                        <input
                          type="checkbox"
                          checked={editing[name]}
                          onChange={(e) =>
                            setEditing({ ...editing, [name]: e.target.checked })
                          }
                        />
                        {label}
                      </label>
                    ))}
                  </div>
                  {error && (
                    <p role="alert" className="notice error">
                      {error}
                    </p>
                  )}
                  <div className="actions">
                    <button disabled={busy}>Guardar producto</button>
                    {editing.id && (
                      <button
                        type="button"
                        className="outline"
                        disabled={busy}
                        onClick={() =>
                          run(async () => {
                            const saved = await api(
                              `/productos/${editing.id}/`,
                              {
                                method: "PATCH",
                                body: { stock: Number(editing.stock) },
                              },
                            );
                            setEditing(saved);
                            await loadProducts();
                          }, "Stock actualizado.")
                        }
                      >
                        Guardar solo stock
                      </button>
                    )}
                  </div>
                </form>
              </section>
            </div>
          )}
          {requestForm && (
            <div className="modal-backdrop">
              <section
                className="card modal"
                role="dialog"
                aria-modal="true"
                aria-labelledby="request-title"
              >
                <h2 id="request-title">Solicitar {requestForm.codigo}</h2>
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    run(async () => {
                      await api("/traspasos/salientes/", {
                        method: "POST",
                        body: {
                          ...requestForm,
                          cantidad: Number(requestForm.cantidad),
                        },
                      });
                      setRequestForm(null);
                      setTab("traspasos");
                      await loadTransfers();
                    }, "Solicitud enviada a SoundShop.");
                  }}
                >
                  <label>
                    Cantidad
                    <input
                      type="number"
                      min="1"
                      step="1"
                      required
                      value={requestForm.cantidad}
                      onChange={(e) =>
                        setRequestForm({
                          ...requestForm,
                          cantidad: e.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Observación
                    <textarea
                      maxLength="500"
                      value={requestForm.observacion}
                      onChange={(e) =>
                        setRequestForm({
                          ...requestForm,
                          observacion: e.target.value,
                        })
                      }
                    />
                  </label>
                  {error && (
                    <p role="alert" className="notice error">
                      {error}
                    </p>
                  )}
                  <div className="actions">
                    <button disabled={busy}>Enviar solicitud</button>
                    <button
                      type="button"
                      className="outline"
                      disabled={busy}
                      onClick={() => setRequestForm(null)}
                    >
                      Cancelar
                    </button>
                  </div>
                </form>
              </section>
            </div>
          )}
        </main>
      )}
      <footer>
        Sinewave Music Pro <span>Inventario y conexión entre sucursales</span>
      </footer>
    </div>
  );
}
