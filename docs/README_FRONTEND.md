# Gestión React de Sinewave

Frontend interno conectado a `/api/v0/` con JWT. Permite CRUD de productos,
consulta de disponibilidad de SoundShop y gestión de traspasos entrantes y
salientes. Las cuentas externas usan directamente `/api/v1/` y no esta interfaz.

Desde la raíz del proyecto:

```bash
npm ci --prefix frontend
npm run dev --prefix frontend
npm test --prefix frontend
npm run build --prefix frontend
```

El modo de desarrollo está en `http://localhost:5173/gestion/` y envía `/api/` a
Django en `127.0.0.1:8000`. La compilación se genera en `dist/`, ignorado por Git;
Django la sirve en `/gestion/` durante la demostración local.

`src/main.jsx` inicia React; `src/App.jsx` coordina sesión y estado. Las páginas
están en `src/pages/`, los componentes compartidos en `src/components/`, el cliente
HTTP en `src/services/`, los estilos en `src/styles/` y las pruebas en `src/tests/`.
Los tokens se guardan en memoria. Una recarga vuelve a solicitar inicio de sesión.

Las instrucciones de backend, cuentas y red están en la
[documentación de API](README_API.md).
