# API e integración de Sinewave Music Pro

La implementación corresponde al intercambio entre sucursales acordado con
SoundShop CL. Django sirve la tienda existente y el nuevo frontend React en
`/gestion/`. La base activa continúa siendo MySQL/MariaDB.

## Ejecutar

Con el servidor MySQL iniciado y `.env.local` configurado:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
cd frontend
npm ci
npm run build
cd ..
python manage.py runserver 0.0.0.0:8000
```

En este equipo se preparó `DJANGO_ALLOWED_HOSTS` con `192.168.1.109`.
La dirección observada el 12 de diciembre de 2026 es:

- Tienda: `http://192.168.1.109:8000/`
- Gestión React: `http://192.168.1.109:8000/gestion/`
- API para SoundShop: `http://192.168.1.109:8000/api/v1`

Ambos computadores deben estar en la misma red. Si cambia tu IP, actualiza
`DJANGO_ALLOWED_HOSTS` y comparte la nueva dirección. Una conexión rechazada desde
el otro computador puede requerir habilitar el puerto TCP 8000 en el firewall
local para esa red privada. No se modificó el firewall automáticamente.

Para desarrollar React con recarga automática, ejecuta `npm run dev` dentro de
`frontend/` y abre `http://localhost:5173/gestion/`. Vite envía `/api/` a Django en
el puerto 8000. Para otro backend se puede usar `VITE_API_URL`, incluyendo
`/api/v0`, y autorizar el origen exacto con `CORS_ALLOWED_ORIGINS`.

## Cuentas y JWT

Las cuentas internas requieren `is_staff=True` y no deben tener un perfil
`SocioIntegracion`. El frontend usa su usuario y contraseña de Django. Una cuenta
comercial normal recibe 403. Si necesitas otra cuenta interna:

```bash
python manage.py createsuperuser
```

La cuenta externa `soundshop` ya fue creada en esta instalación. Su contraseña
está en `INTEGRACION_PASSWORD` dentro de `.env.local`. Compártela con tu compañero
por privado junto con el usuario, sin enviarle el archivo completo: también
contiene claves de tu base de datos y del servidor.

En otra instalación se crea con:

```bash
python manage.py crear_socio --username soundshop --nombre 'SoundShop CL'
```

El comando solicita una clave oculta o toma `INTEGRACION_PASSWORD` del entorno.
No cambia cuentas existentes. Las cuentas externas no pueden iniciar una sesión
web ni acceder al panel o a `/api/v0/`. Las cuentas internas no acceden a
`/api/v1/`. Los permisos se vuelven a consultar en la base con cada petición.

El access token dura 15 minutos y el refresh dura 8 horas. Se envía
`Authorization: Bearer <access>`. Renovar rota el refresh y revoca el anterior.
Cerrar sesión revoca el refresh; un access ya emitido vence por su propio plazo.
React conserva ambos tokens en memoria, por lo que al recargar la página hay
que iniciar sesión nuevamente. Ante un 401 intenta renovar una vez; ante 403
muestra un mensaje de permisos. Las claves locales de Django/JWT son aleatorias
y están excluidas de Git. Para un despliegue público se necesita HTTPS,
`DJANGO_DEBUG=false` y servir `frontend/dist/assets` desde el servidor web en
`/gestion/assets/`; el servidor de desarrollo no es un despliegue de producción.

## API interna, v0

Todas las rutas requieren una cuenta interna y JWT, salvo login/refresh.

| Método | Ruta bajo `/api/v0/` | Función |
| --- | --- | --- |
| POST | `auth/login/` | Recibe username/password; devuelve access/refresh |
| POST | `auth/refresh/` | Recibe refresh; devuelve nuevos tokens |
| POST | `auth/logout/` | Revoca el refresh de la cuenta autenticada |
| GET | `auth/me/` | Cuenta y sucursal autenticadas |
| GET | `opciones/` | Categorías y marcas para el formulario |
| GET, POST | `productos/` | Listar o crear productos |
| GET, PUT, PATCH, DELETE | `productos/<id>/` | Consultar, editar o eliminar |
| GET | `traspasos/entrantes/` | Solicitudes recibidas de otras sucursales |
| POST | `traspasos/entrantes/<id>/despachar/` | Descuenta stock y registra despacho |
| POST | `traspasos/entrantes/<id>/rechazar/` | Rechaza sin descontar stock |
| GET | `soundshop/productos/?q=texto` | Django consulta el catálogo externo |
| GET, POST | `traspasos/salientes/` | Lista local o solicitud enviada a SoundShop |
| POST | `traspasos/salientes/<id>/actualizar/` | Consulta y guarda estado remoto |
| POST | `traspasos/salientes/<id>/recibir/` | Confirma al proveedor y suma stock una vez |

Ejemplo de creación (usa un ID real de categoría de `opciones/`):

```json
{"sku":"COMUN-001","nombre":"Producto compartido","precio":89990,"stock":8,"categoria":1,"marca":null,"activo":true}
```

`sku` corresponde a `Producto.codigo_sku`. La API interna usa `sku`; el contrato
externo usa `codigo`. Son el mismo identificador de negocio. `precio` está en
pesos chilenos enteros, no admite negativos. `stock` requiere un entero JSON no
negativo. SKU duplicado, categorías inexistentes y campos inválidos devuelven
400 con errores por campo. GET inexistente devuelve 404. DELETE devuelve 204;
si el producto tiene ventas o traspasos asociados devuelve 409. Se puede
inactivar en React para conservar el historial. Los productos inactivos no
aparecen en la tienda ni en la disponibilidad externa y no se pueden comprar.

## API externa, v1

Se respetan las rutas y campos del documento de SoundShop. Los ejemplos no son
credenciales reales. Para obtener el token:

```http
POST /api/v1/auth/token/
Content-Type: application/json

{"username":"soundshop","password":"<clave privada>"}
```

Respuesta 200: `{"access":"<jwt>","refresh":"<refresh>"}`.
También existe `POST /api/v1/auth/token/refresh/`.

| Método | Ruta bajo `/api/v1/` | Respuesta y efecto |
| --- | --- | --- |
| GET | `productos/disponibilidad/` | 200, sucursal y lista `productos`; filtro opcional `q` |
| GET | `productos/disponibilidad/?codigo=SW-001` | 200, un producto; 404 si no existe/está inactivo |
| POST | `solicitudes-traspaso/` | 201, guarda pendiente, sin descontar stock |
| GET | `solicitudes-traspaso/<id>/` | 200, estado; solo solicitudes de esa cuenta |
| POST | `confirmaciones-recepcion/` | 201 la primera vez, 200 si ya se confirmó |

Disponibilidad individual:

```json
{"sucursal":"Sinewave Music Pro","codigo":"SW-001","nombre":"Guitarra","marca":"Fender","categoria":"Guitarras","precio":89990,"stock":8,"disponible":true}
```

Solicitud:

```json
{"codigo":"SW-001","cantidad":2,"observacion":"Reposición de inventario"}
```

Respuesta identificable:

```json
{"id":2,"codigo":"SW-001","producto":"Guitarra","cantidad":2,"estado":"pendiente","estado_texto":"Pendiente","sucursal_solicitante":"SoundShop CL","observacion":"Reposición de inventario","fecha":"2026-12-12T12:00:00-03:00","actualizada":"2026-12-12T12:00:00-03:00"}
```

La cantidad debe ser un entero JSON mayor o igual a 1. Falta de datos: 400;
código inexistente: 404; stock insuficiente: 409, por ejemplo
`{"detail":"La cantidad supera el stock disponible.","codigo":"SW-001","stock":1}`.

Confirmación: `{"solicitud_id":2,"observacion":"Recibidas 2 unidades."}`.
Solo procede si estaba despachada o ya recibida. Un estado incompatible devuelve
409 con `detail` y `estado`. Una solicitud de otra cuenta devuelve 404.
Sin JWT o con token inválido devuelve 401, y una cuenta sin permisos recibe 403.
El servidor obtiene la sucursal solicitante desde la cuenta autenticada, nunca
confía en un nombre enviado por el cliente.

## Flujo entre las dos tiendas

Como proveedor, entra a React, pestaña Traspasos. La solicitud enviada por tu
compañero aparece en Solicitudes recibidas. Despachar bloquea la solicitud y el
producto con `select_for_update`, vuelve a comprobar stock y lo descuenta dentro
de `transaction.atomic`. Repetir el despacho no vuelve a descontar. Rechazar solo
procede para pendientes. El compañero consulta el estado y confirma la recepción.
La confirmación no vuelve a descontar stock.

Como cliente, configura los datos que entregue SoundShop en `.env.local` y
reinicia Django:

```dotenv
SOUNDSHOP_URL=http://<IP-del-companero>:8001/api/v1
SOUNDSHOP_USERNAME=<usuario-creado-en-SoundShop>
SOUNDSHOP_PASSWORD=<clave-privada>
```

En la pestaña SoundShop CL consulta disponibilidad y solicita un producto. Debe
existir un producto local con exactamente el mismo SKU. No se renombran códigos
existentes automáticamente; acuerden uno común antes de la demostración.
La solicitud remota se guarda con su ID. Cuando el compañero despache, usa
Consultar estado y después Confirmar recepción. Django confirma al proveedor y
suma las unidades en una transacción. Una segunda recepción devuelve el mismo
resultado sin sumar de nuevo. Si la respuesta externa se perdió después de
confirmar, se puede repetir: la confirmación remota idempotente permite completar
el registro local.

El cliente HTTP tiene timeout de 8 segundos, verifica JSON y los campos mínimos,
y no sigue redirecciones. Un 401 remoto obtiene otro token y reintenta una sola
vez; un 403 no se reintenta. Los errores remotos se presentan como 502 con un
mensaje y `codigo_remoto`, para no confundir la sesión interna con la sesión del
servidor externo. No se repiten automáticamente solicitudes POST ante errores
de red, porque el contrato no incluye una clave de idempotencia al crear: si
se pierde la respuesta de creación, hay que revisar con el proveedor antes de
reintentar. Las confirmaciones sí permiten repetición.

## Verificación y entrega

```bash
python manage.py check --database default
python manage.py makemigrations --check --dry-run
python manage.py test --no-input
cd frontend
npm test
npm run build
```

La suite incluye pruebas de la tienda anterior, CRUD, JWT, aislamiento entre
versiones, acceso a solicitudes ajenas, validaciones, stock insuficiente,
despacho repetido, recepción repetida y fallos HTTP de SoundShop.
Las pruebas del consumidor usan respuestas simuladas del contrato, identificadas
como tales. La verificación de React usa Chromium con una base temporal y limpia
sus datos al finalizar. Las evidencias se guardan en `docs/evidencias/`.

La matriz de endpoints internos, publicados y consumidos está en
`docs/entrega/Sinewave_API_E4.xlsx`; se tomó como referencia la estructura del
Excel CRUD aportado. Incluye la situación de los 20 indicadores reales de la
pauta, sin asumir que las marcas de ejemplo del original sean una calificación.

Falta la prueba con el computador de SoundShop, con sus credenciales y red real.
Capturen ambos sentidos: consultar disponibilidad, solicitar, despachar,
consultar estado y confirmar recepción; registren stock antes/después e IDs.
Agreguen esas evidencias a la entrega. El repositorio de backend y frontend es
https://github.com/mariajesus-io/sinewave.

## Preparar la defensa

Explica el recorrido `React → /api/v0/ → serializer → ORM → MySQL`, y luego
`Django cliente → JWT de SoundShop → /api/v1/ del proveedor`.
Un JWT firmado permite verificar quién hizo la solicitud y si venció; los
permisos deciden qué puede hacer esa cuenta. Un serializer convierte y valida
JSON. El ORM realiza consultas y persiste datos. Una transacción mantiene juntos
el cambio de estado y el de stock, y el bloqueo evita despachos simultáneos sobre
las mismas unidades. La confirmación repetida se detecta antes de modificar stock.
Revisa `api/auth.py`, `permissions.py`, `serializers.py`, `api/views/v1.py`,
`api/services/traspasos.py`, `api/services/soundshop.py` y `frontend/src/services/api.js` para explicar esas decisiones.

El registro de apoyo de IA está en `docs/api/REGISTRO_IA_E4.md`. La comprensión y la
defensa individual deben hacerlas los estudiantes.


## Revisión posterior de la rúbrica

La estructura de carpetas y las pruebas se revisaron en
`docs/evaluaciones/REVISION_RUBRICA_E4.md`. El backend incluye una prueba de
contrato con peticiones HTTP reales contra un proveedor local en la base de
pruebas. Comprueba JWT, catálogo, solicitud, seguimiento y recepción, además de
la persistencia. Es una comprobación local: no sustituye la demostración con
el computador ni el proyecto independiente de SoundShop.
