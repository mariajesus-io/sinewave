import React from "react";
import { api } from "../services/api";
import { money } from "../utils/format";

const initialProduct = {
  sku: "",
  nombre: "",
  descripcion: "",
  precio: 0,
  stock: 0,
  categoria: "",
  marca: "",
  imagen: "",
  destacado: false,
  activo: true,
  es_caja_sorpresa: false,
};

export default function InventoryPage({
  products,
  options,
  search,
  setSearch,
  filtered,
  setEditing,
  run,
  loadProducts,
  busy,
}) {
  return (
    <>
      <div className="stats">
        <div>
          <span>Productos</span>
          <strong>{products.length}</strong>
        </div>
        <div>
          <span>Unidades en inventario</span>
          <strong>{products.reduce((sum, p) => sum + p.stock, 0)}</strong>
        </div>
        <div>
          <span>Sin stock</span>
          <strong>{products.filter((p) => !p.stock).length}</strong>
        </div>
      </div>
      <section className="card">
        <div className="toolbar">
          <div>
            <h2>Catálogo de productos</h2>
            <p>Los cambios se guardan en la base de datos de la tienda.</p>
          </div>
          <button
            disabled={busy}
            onClick={() =>
              setEditing({
                ...initialProduct,
                categoria: options.categorias[0]?.id || "",
              })
            }
          >
            + Nuevo producto
          </button>
        </div>
        <label className="search">
          Buscar en el catálogo
          <input
            placeholder="Nombre o SKU…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Producto / SKU</th>
                <th>Categoría</th>
                <th>Precio</th>
                <th>Stock</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((p) => (
                <tr key={p.id}>
                  <td>
                    <strong>{p.nombre}</strong>
                    <small>{p.sku}</small>
                  </td>
                  <td>{p.categoria_nombre}</td>
                  <td className="number">{money(p.precio)}</td>
                  <td className="number">{p.stock}</td>
                  <td>
                    <span
                      className={`badge ${p.activo ? "recibida" : "rechazada"}`}
                    >
                      {p.activo ? "Activo" : "Inactivo"}
                    </span>
                  </td>
                  <td>
                    <div className="actions">
                      <button
                        className="text"
                        disabled={busy}
                        onClick={() =>
                          run(async () =>
                            setEditing(await api(`/productos/${p.id}/`)),
                          )
                        }
                      >
                        Ver / editar
                      </button>
                      <button
                        className="text danger"
                        disabled={busy}
                        onClick={() => {
                          if (window.confirm(`¿Eliminar ${p.nombre}?`))
                            run(async () => {
                              await api(`/productos/${p.id}/`, {
                                method: "DELETE",
                              });
                              await loadProducts();
                            }, "Producto eliminado.");
                        }}
                      >
                        Eliminar
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!filtered.length && (
            <p className="empty">No hay productos que coincidan.</p>
          )}
        </div>
      </section>
    </>
  );
}
