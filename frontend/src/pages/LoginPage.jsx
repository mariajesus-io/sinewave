import React from "react";

export default function LoginPage({
  credentials,
  setCredentials,
  error,
  busy,
  login,
}) {
  return (
    <main className="login">
      <section className="intro">
        <p className="eyebrow">EL RITMO DE TU TIENDA</p>
        <h1>
          Todo tu inventario.
          <br />
          <em>Una sola conexión.</em>
        </h1>
        <p>
          Gestiona el catálogo y coordina traspasos de productos con otras
          sucursales.
        </p>
        <div className="sound-bars" aria-hidden="true">
          {[30, 55, 82, 48, 100, 63, 38, 74, 45, 90, 56, 32].map((h, i) => (
            <i key={i} style={{ height: h }} />
          ))}
        </div>
      </section>
      <form className="card login-card" onSubmit={login}>
        <span className="tag">ACCESO INTERNO</span>
        <h2>Inicia sesión</h2>
        <p>Usa tu cuenta de personal de la tienda.</p>
        <label>
          Usuario
          <input
            autoComplete="username"
            required
            value={credentials.username}
            onChange={(e) =>
              setCredentials({ ...credentials, username: e.target.value })
            }
          />
        </label>
        <label>
          Contraseña
          <input
            type="password"
            autoComplete="current-password"
            required
            value={credentials.password}
            onChange={(e) =>
              setCredentials({ ...credentials, password: e.target.value })
            }
          />
        </label>
        {error && (
          <div role="alert" className="notice error">
            {error}
          </div>
        )}
        <button disabled={busy}>
          {busy ? "Conectando…" : "Entrar a gestión →"}
        </button>
      </form>
    </main>
  );
}
