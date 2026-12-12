let tokens = null;
let renewing = null;
const base = import.meta.env?.VITE_API_URL || "/api/v0";
export function setTokens(value) {
  tokens = value;
}
export function getTokens() {
  return tokens;
}
export function errorText(data, status) {
  if (status === 403) return "Tu cuenta no tiene permiso para esta operación.";
  if (status >= 500 && !data?.detail)
    return "El servicio no está disponible. Intenta nuevamente.";
  if (data?.detail) return String(data.detail);
  return (
    Object.entries(data || {})
      .map(
        ([key, value]) =>
          `${key}: ${Array.isArray(value) ? value.join(" ") : value}`,
      )
      .join(" · ") || `No se pudo completar la solicitud (${status}).`
  );
}
async function read(response) {
  if (response.status === 204) return null;
  try {
    return await response.json();
  } catch {
    return {};
  }
}
export async function api(path, options = {}, retry = true) {
  let response;
  try {
    response = await fetch(base + path, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(tokens ? { Authorization: `Bearer ${tokens.access}` } : {}),
        ...options.headers,
      },
      body:
        options.body === undefined ? undefined : JSON.stringify(options.body),
    });
  } catch {
    throw new Error("No se pudo conectar con el servidor. Revisa tu conexión.");
  }
  if (
    response.status === 401 &&
    retry &&
    tokens?.refresh &&
    !["/auth/login/", "/auth/refresh/"].includes(path)
  ) {
    if (!renewing) {
      renewing = (async () => {
        const refreshed = await fetch(base + "/auth/refresh/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh: tokens.refresh }),
        });
        if (!refreshed.ok)
          throw new Error("Tu sesión venció. Inicia sesión nuevamente.");
        tokens = await refreshed.json();
      })().finally(() => {
        renewing = null;
      });
    }
    try {
      await renewing;
    } catch {
      tokens = null;
      globalThis.dispatchEvent?.(new Event("session-expired"));
      throw new Error("Tu sesión venció. Inicia sesión nuevamente.");
    }
    const retryOptions =
      path === "/auth/logout/"
        ? { ...options, body: { refresh: tokens.refresh } }
        : options;
    return api(path, retryOptions, false);
  }
  const data = await read(response);
  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("/auth/login")) {
      tokens = null;
      globalThis.dispatchEvent?.(new Event("session-expired"));
    }
    throw new Error(
      response.status === 401
        ? path === "/auth/login/"
          ? "Usuario o contraseña incorrectos."
          : "Tu sesión venció. Inicia sesión nuevamente."
        : errorText(data, response.status),
    );
  }
  return data;
}
