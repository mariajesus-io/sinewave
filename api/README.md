# API de Sinewave

Sinewave Music Pro publica su API y consume la de SoundShop CL. Cada sistema
mantiene su propia base de datos y sus propias cuentas.

## Autenticación

La API interna requiere una cuenta de personal. La externa requiere un perfil
`SocioIntegracion` activo, creado con `python manage.py crear_socio`.

| Operación | Endpoint | JSON enviado |
| --- | --- | --- |
| Login interno | `POST /api/v0/auth/login/` | `{"username":"operador","password":"<clave>"}` |
| Renovar sesión interna | `POST /api/v0/auth/refresh/` | `{"refresh":"<refresh>"}` |
| Cerrar sesión interna | `POST /api/v0/auth/logout/` | `{"refresh":"<refresh>"}` |
| Token externo | `POST /api/v1/auth/token/` | `{"username":"soundshop","password":"<clave>"}` |
| Renovar token externo | `POST /api/v1/auth/token/refresh/` | `{"refresh":"<refresh>"}` |

Login y renovación devuelven `{"access":"<jwt>","refresh":"<refresh>"}`.
Las solicitudes protegidas envían `Authorization: Bearer <access>`.
El access dura 15 minutos y el refresh 8 horas. La renovación rota el refresh;
el cierre de sesión lo revoca. Las cuentas internas y externas tienen permisos
separados. Sin token válido se responde 401 y sin permiso, 403.

## API interna

Rutas bajo `/api/v0/`, utilizadas por React:

| Método | Ruta | Función |
| --- | --- | --- |
| GET | `auth/me/` | Cuenta autenticada |
| GET | `opciones/` | Categorías y marcas |
| GET, POST | `productos/` | Listar o crear productos |
| GET, PUT, PATCH, DELETE | `productos/<id>/` | Consultar, editar o eliminar |
| GET | `traspasos/entrantes/` | Solicitudes de otras sucursales |
| POST | `traspasos/entrantes/<id>/despachar/` | Despachar y descontar stock |
| POST | `traspasos/entrantes/<id>/rechazar/` | Rechazar sin descontar |
| GET | `soundshop/productos/?q=texto` | Consultar catálogo externo |
| GET, POST | `traspasos/salientes/` | Consultar o enviar solicitudes |
| POST | `traspasos/salientes/<id>/actualizar/` | Consultar estado remoto |
| POST | `traspasos/salientes/<id>/recibir/` | Confirmar y sumar stock una vez |

Ejemplo de producto; usa un ID de categoría devuelto por `opciones/`:

```json
{"sku":"COMUN-001","nombre":"Guitarra","precio":89990,"stock":8,"categoria":1,"marca":null,"activo":true}
```

El precio está en CLP enteros y el stock requiere un entero JSON no negativo.
Los errores por campo devuelven 400. Un recurso inexistente devuelve 404.
Eliminar devuelve 204; si hay ventas o traspasos asociados, 409. Se puede
inactivar el producto para conservar su historial.

## API externa

Rutas bajo `/api/v1/`, para cuentas de integración:

| Método | Ruta | Resultado |
| --- | --- | --- |
| GET | `productos/disponibilidad/` | Catálogo activo; admite `q` |
| GET | `productos/disponibilidad/?codigo=COMUN-001` | Un producto por código |
| POST | `solicitudes-traspaso/` | Solicitud pendiente, 201 |
| GET | `solicitudes-traspaso/<id>/` | Estado de una solicitud propia |
| POST | `confirmaciones-recepcion/` | Recibida, 201; repetición, 200 |

La disponibilidad devuelve `sucursal` y `productos`. Cada producto contiene
`codigo`, `nombre`, `marca`, `categoria`, `precio`, `stock` y `disponible`.
La consulta por código devuelve esos campos directamente junto con `sucursal`.

Solicitud:

```json
{"codigo":"COMUN-001","cantidad":2,"observacion":"Reposición"}
```

La respuesta contiene `id`, `codigo`, `producto`, `cantidad`, `estado`,
`estado_texto`, `sucursal_solicitante`, `observacion`, `fecha` y `actualizada`.
La cantidad debe ser un entero positivo. Stock insuficiente devuelve 409 con
`detail`, `codigo` y `stock`. Solo la cuenta creadora consulta o confirma su solicitud.

Confirmación:

```json
{"solicitud_id":2,"observacion":"Recibidas 2 unidades."}
```

Los estados son `pendiente`, `despachada`, `rechazada` y `recibida`.
El stock se descuenta al despachar. La confirmación exige que se haya despachado;
repetir un despacho o una recepción no vuelve a cambiar el stock.

## Consumir SoundShop

Configura los datos entregados por tu compañero y reinicia Django:

```dotenv
SOUNDSHOP_URL=http://<IP-del-companero>:8001/api/v1
SOUNDSHOP_USERNAME=<usuario-creado-en-SoundShop>
SOUNDSHOP_PASSWORD=<clave-privada>
```

En React consulta SoundShop, solicita un producto con un SKU existente en Sinewave,
consulta el estado y confirma la recepción cuando lleguen las unidades.
El cliente aplica un timeout de 8 segundos. Ante 401 renueva el token y reintenta
una vez; los errores remotos se presentan como 502 con un mensaje comprensible.
Un POST de creación no se repite automáticamente ante un error de red, porque
podría haberse registrado. Revisa con el proveedor antes de volver a enviarlo.
