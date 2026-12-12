import React from "react";
import { api } from "../services/api";
import { money } from "../utils/format";

export default function SoundShopPage({
  catalog,
  remoteQuery,
  setRemoteQuery,
  run,
  setCatalog,
  busy,
  setRequestForm,
}) {
  return (
    <section className="card">
      <span className="tag">SUCURSAL CONECTADA</span>
      <h2>Catálogo de SoundShop CL</h2>
      <p>
        Consulta su disponibilidad y solicita productos con el mismo SKU que tu
        catálogo.
      </p>
      <form
        className="toolbar"
        onSubmit={(e) => {
          e.preventDefault();
          run(async () =>
            setCatalog(
              (
                await api(
                  `/soundshop/productos/?q=${encodeURIComponent(remoteQuery)}`,
                )
              ).productos,
            ),
          );
        }}
      >
        <label className="search">
          Buscar producto externo
          <input
            value={remoteQuery}
            onChange={(e) => setRemoteQuery(e.target.value)}
            placeholder="Nombre o código…"
          />
        </label>
        <button disabled={busy}>Consultar disponibilidad</button>
      </form>
      <div className="remote-grid">
        {catalog.map((p) => (
          <article className="remote-product" key={p.codigo}>
            <small>{p.codigo}</small>
            <h3>{p.nombre}</h3>
            <p>
              {p.marca} · {p.categoria}
            </p>
            <strong>{money(p.precio)}</strong>
            <p>{p.stock} unidades disponibles</p>
            <button
              disabled={busy || !p.stock}
              onClick={() =>
                setRequestForm({
                  codigo: p.codigo,
                  cantidad: 1,
                  observacion: "",
                })
              }
            >
              Solicitar traspaso
            </button>
          </article>
        ))}
      </div>
      {!catalog.length && (
        <p className="empty">
          Consulta el catálogo para ver el stock disponible.
        </p>
      )}
    </section>
  );
}
