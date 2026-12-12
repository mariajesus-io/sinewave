import React from "react";

export default function TransferTable({ rows, incoming = false, busy, act }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Solicitud</th>
            <th>Producto</th>
            <th>Unidades</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id}>
              <td>
                #{incoming ? r.id : r.solicitud_id}
                <small>
                  {incoming ? r.sucursal_solicitante : "SoundShop CL"}
                </small>
              </td>
              <td>
                <strong>{r.producto}</strong>
                <small>
                  {r.codigo} · {r.observacion || "Sin observación"}
                </small>
              </td>
              <td className="number">{r.cantidad}</td>
              <td>
                <span className={`badge ${r.estado}`}>{r.estado}</span>
              </td>
              <td>
                <div className="actions">
                  {incoming ? (
                    r.estado === "pendiente" && (
                      <>
                        <button
                          disabled={busy}
                          onClick={() => act("entrantes", r.id, "despachar")}
                        >
                          Despachar
                        </button>
                        <button
                          className="outline"
                          disabled={busy}
                          onClick={() => act("entrantes", r.id, "rechazar")}
                        >
                          Rechazar
                        </button>
                      </>
                    )
                  ) : (
                    <>
                      <button
                        className="outline"
                        disabled={busy || r.recibida_local}
                        onClick={() => act("salientes", r.id, "actualizar")}
                      >
                        Consultar estado
                      </button>
                      <button
                        disabled={
                          busy ||
                          r.recibida_local ||
                          !["despachada", "recibida"].includes(r.estado)
                        }
                        onClick={() => act("salientes", r.id, "recibir")}
                      >
                        {r.recibida_local ? "Recibido" : "Confirmar recepción"}
                      </button>
                    </>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && <p className="empty">Todavía no hay solicitudes.</p>}
    </div>
  );
}
