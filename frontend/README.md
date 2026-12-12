# Gestión React de Sinewave

Frontend interno conectado a `/api/v0/` con JWT. Permite CRUD de productos,
consulta de disponibilidad de SoundShop y gestión de traspasos entrantes y
salientes. Las cuentas externas usan directamente `/api/v1/` y no esta interfaz.

Desde esta carpeta:

```bash
npm ci
npm run dev
npm test
npm run build
```

El modo de desarrollo está en `http://localhost:5173/gestion/` y envía `/api/` a
Django en `127.0.0.1:8000`. La compilación se genera en `dist/`, ignorado por Git;
Django la sirve en `/gestion/` durante la demostración local.

`src/main.jsx` inicia React; `src/App.jsx` coordina sesión y estado. Las páginas
están en `src/pages/`, los componentes compartidos en `src/components/`, el cliente
HTTP en `src/services/`, los estilos en `src/styles/` y las pruebas en `src/tests/`.
Los tokens se guardan en memoria. Una recarga vuelve a solicitar inicio de sesión.

Las instrucciones de backend, cuentas y red están en la
[guía de API](../docs/api/GUIA_API_E4.md).
