import React from "react";
import TransferTable from "../components/TransferTable";

export default function TransfersPage({
  incoming,
  outgoing,
  busy,
  transferAction,
  run,
  loadTransfers,
}) {
  return (
    <>
      <div className="toolbar">
        <h2>Movimientos entre sucursales</h2>
        <button
          className="outline"
          disabled={busy}
          onClick={() => run(loadTransfers)}
        >
          Actualizar listas
        </button>
      </div>
      <section className="card">
        <h2>Solicitudes recibidas</h2>
        <p>
          Despachar descuenta unidades de tu inventario. Rechazar conserva el
          stock.
        </p>
        <TransferTable
          rows={incoming}
          incoming
          busy={busy}
          act={transferAction}
        />
      </section>
      <section className="card">
        <h2>Solicitudes a SoundShop</h2>
        <p>
          Consulta el estado antes de recibir. La recepción suma las unidades
          una sola vez.
        </p>
        <TransferTable rows={outgoing} busy={busy} act={transferAction} />
      </section>
    </>
  );
}
