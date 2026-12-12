import test from "node:test";
import assert from "node:assert/strict";
import { api, setTokens, getTokens } from "../services/api.js";
const response = (status, data) => ({
  status,
  ok: status >= 200 && status < 300,
  json: async () => data,
});
test("envía Bearer, renueva ante 401 y repite una sola vez", async () => {
  setTokens({ access: "old", refresh: "refresh-old" });
  const calls = [];
  const responses = [
    response(401, {}),
    response(200, { access: "new", refresh: "refresh-new" }),
    response(200, [{ id: 1 }]),
  ];
  globalThis.fetch = async (...args) => {
    calls.push(args);
    return responses.shift();
  };
  assert.deepEqual(await api("/productos/"), [{ id: 1 }]);
  assert.equal(calls[0][1].headers.Authorization, "Bearer old");
  assert.equal(calls[2][1].headers.Authorization, "Bearer new");
  assert.equal(getTokens().refresh, "refresh-new");
});
test("403 muestra permisos sin borrar sesión ni reintentar", async () => {
  setTokens({ access: "valid", refresh: "r" });
  let count = 0;
  globalThis.fetch = async () => {
    count++;
    return response(403, {});
  };
  await assert.rejects(api("/productos/"), /permiso/);
  assert.equal(count, 1);
  assert.equal(getTokens().access, "valid");
});
test("refresh vencido cierra sesión y no sigue intentando", async () => {
  setTokens({ access: "old", refresh: "r" });
  let count = 0;
  globalThis.fetch = async () => {
    count++;
    return response(401, {});
  };
  await assert.rejects(api("/productos/"), /sesión venció/);
  assert.equal(count, 2);
  assert.equal(getTokens(), null);
});
test("errores de campos y de red son comprensibles", async () => {
  setTokens(null);
  globalThis.fetch = async () => response(400, { sku: ["Ya existe."] });
  await assert.rejects(api("/productos/"), /sku: Ya existe/);
  globalThis.fetch = async () => {
    throw new TypeError();
  };
  await assert.rejects(api("/productos/"), /conectar/);
});

test("logout renueva el access vencido y revoca el refresh rotado", async () => {
  setTokens({ access: "old", refresh: "refresh-old" });
  const calls = [];
  const replies = [
    response(401, {}),
    response(200, { access: "new", refresh: "refresh-new" }),
    response(204, null),
  ];
  globalThis.fetch = async (...args) => {
    calls.push(args);
    return replies.shift();
  };
  await api("/auth/logout/", {
    method: "POST",
    body: { refresh: "refresh-old" },
  });
  assert.equal(calls[2][1].headers.Authorization, "Bearer new");
  assert.equal(JSON.parse(calls[2][1].body).refresh, "refresh-new");
});
