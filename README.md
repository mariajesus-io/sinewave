# Sinewave Music Pro

Tienda Django con MySQL, panel administrativo, gestión de productos y ventas,
y una API REST con JWT para conectar Sinewave con otras aplicaciones.
El frontend React permite administrar el inventario y los traspasos con SoundShop CL.

## Instalación

Necesitas Python, Node.js y un servidor MySQL o MariaDB. Para instalar
`mysqlclient`, en Debian/Ubuntu usa `default-libmysqlclient-dev`, `build-essential`
y `pkg-config`; en Fedora, `mariadb-connector-c-devel`, `python3-devel` y `gcc`.

Crea la base y el usuario desde una sesión administrativa de MySQL:

```sql
CREATE DATABASE sinewave CHARACTER SET utf8mb4;
CREATE USER 'sinewave'@'127.0.0.1' IDENTIFIED BY 'cambia_esta_clave';
GRANT ALL PRIVILEGES ON sinewave.* TO 'sinewave'@'127.0.0.1';
```

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env.local
```

Completa las credenciales MySQL y las claves de Django y JWT en `.env.local`.
Si el archivo ya existe, edítalo sin reemplazar sus valores. Django lo carga
al iniciar; las variables del entorno tienen prioridad.

```bash
python manage.py migrate
python manage.py createsuperuser
npm ci --prefix frontend
npm run build --prefix frontend
python manage.py runserver 0.0.0.0:8000
```

En esta instalación, la base activa es `sinewave_migrada`. Si utilizas el servidor
MariaDB local de `.mysql-data`, puedes iniciarlo en otra terminal:

```bash
mariadbd --no-defaults --datadir="$PWD/.mysql-data" --tmpdir=/tmp \
  --socket=/tmp/sinewave-mysql.sock --pid-file=/tmp/sinewave-mysql.pid \
  --port=3306 --bind-address=127.0.0.1 \
  --log-error="$PWD/.mysql-data/server.log"
```

## Acceso

- `/`: tienda.
- `/login/`: inicio de sesión de la tienda y del panel.
- `/panel/`: catálogo, clientes, ventas, cuentas y reportes.
- `/gestion/`: inventario y traspasos en React, con JWT.
- `/api/v0/`: servicios del frontend interno.
- `/api/v1/`: servicios para aplicaciones externas.

El personal necesita `is_staff=True`. Las cuentas de integración se crean
por separado y solo acceden a `/api/v1/`. Los pedidos verifican precios y stock
en la base de datos y se guardan en una transacción. Los pagos se registran
pendientes de confirmación desde el panel.

## Conexión con SoundShop CL

Para recibir solicitudes de tu compañero, crea su cuenta:

```bash
python manage.py crear_socio --username soundshop --nombre 'SoundShop CL'
```

La contraseña se solicita de forma oculta o se toma de `INTEGRACION_PASSWORD`.
Para consumir su API, configura `SOUNDSHOP_URL`, `SOUNDSHOP_USERNAME` y
`SOUNDSHOP_PASSWORD` en `.env.local` y reinicia Django. Ambos sistemas deben
compartir los códigos de producto que intercambien.

La dirección local preparada es `http://192.168.1.109:8000`.
Agrega tu IP actual a `DJANGO_ALLOWED_HOSTS` y conecta ambos equipos a la misma
red. Las rutas, los permisos y los ejemplos JSON están en [la documentación de la API](docs/README_API.md).

## Desarrollo y comprobación

```bash
python manage.py check --database default
python manage.py test --no-input
npm test --prefix frontend
```

Para desarrollar React con recarga automática, consulta [el README del frontend](docs/README_FRONTEND.md).

## Carpetas

- `sinewave/`: configuración y rutas principales.
- `tienda/`: modelos, tienda, panel, plantillas y recursos estáticos.
- `api/`: autenticación, endpoints, servicios, migraciones y pruebas.
- `frontend/`: interfaz React, estilos y pruebas del cliente HTTP.
- `docs/`: README técnicos de la API y del frontend.

Las credenciales, los datos de MySQL, los archivos subidos y las dependencias
locales se excluyen de Git. La compilación React está en `frontend/dist/`.
