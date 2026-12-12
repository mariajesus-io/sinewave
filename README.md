# Sinewave Music Pro

Tienda Django con panel administrativo propio en `/panel/`, autenticación de Django,
CRUD de clientes, productos, categorías, marcas y ventas, y 20 reportes hechos con ORM.
La ruta `/admin/` de Django no está habilitada.

## Preparar MySQL

El proyecto usa el backend MySQL de Django (también compatible con MariaDB).
Necesitas un servidor MySQL y las bibliotecas de desarrollo de su cliente para
instalar `mysqlclient` (Debian/Ubuntu: `default-libmysqlclient-dev`, `build-essential`
y `pkg-config`; Fedora: `mariadb-connector-c-devel`, `python3-devel` y `gcc`).

Crea la base y un usuario desde una sesión administrativa de MySQL:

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
# Edita .env.local con tus credenciales antes de continuar.
python manage.py migrate
python manage.py runserver
```

Django carga `.env.local` automáticamente. Las variables del entorno tienen
prioridad. No reemplaces un `.env.local` existente: actualiza sus valores.
`backups/db.sqlite3` queda como respaldo y ya no es la base activa.

En este equipo, `.env.local` apunta a `sinewave_migrada`, con los datos trasladados
desde SQLite; la base anterior `sinewave` se conserva. El servidor instalado es
MariaDB 11.8, compatible con el backend MySQL. Si usas la carpeta local
`.mysql-data`, puedes iniciar el servidor así (déjalo abierto en otra terminal):

```bash
mariadbd --no-defaults --datadir="$PWD/.mysql-data" --tmpdir=/tmp \
  --socket=/tmp/sinewave-mysql.sock --pid-file=/tmp/sinewave-mysql.pid \
  --port=3306 --bind-address=127.0.0.1 \
  --log-error="$PWD/.mysql-data/server.log"
```

Si necesitas una cuenta de acceso nueva, ejecuta `python manage.py createsuperuser`.
Este comando crea la cuenta, aunque el sitio no usa Django Admin.
Entra a `http://127.0.0.1:8000/login/` y luego a `/panel/`. Las cuentas normales
pueden entrar a la tienda; solo las cuentas con `is_staff=True` acceden al panel.

## Usar el panel

- `/panel/`: resumen.
- `/panel/productos/`, `/panel/categorias/`, `/panel/marcas/`: catálogo.
- `/panel/clientes/`: clientes comerciales. Desactiva clientes desde el formulario
  para conservar el historial de ventas.
- `/panel/pedidos/`: ventas. Al abrir una venta se agregan productos y pagos;
  el total se recalcula al guardar o eliminar detalles.
- `/panel/cuentas/`: cuentas de acceso, solo para superusuarios. La contraseña se
  guarda con el hash de Django.
- `/panel/reportes/`: indicadores y tabla de 20 consultas ORM del caso Tienda.

Los formularios son HTML sencillo. Las vistas leen `request.POST` y guardan con
el ORM de Django, sin `forms.py`. Todos tienen CSRF; la eliminación y el cierre
de sesión requieren POST.
Un usuario sin sesión vuelve a `/login/` al entrar a cualquier ruta protegida.

## Pedidos desde la tienda

El carrito permanece en el navegador hasta confirmar. Al enviar `/checkout/`,
Django exige una cuenta con perfil de cliente activo, comprueba productos y stock
en MySQL y calcula el precio y el despacho desde la base de datos. Guarda el
pedido, sus detalles y un pago pendiente en una transacción, y descuenta el
stock. Un identificador único evita pedidos duplicados al repetir el envío.
`/historial/` muestra únicamente los pedidos de la cuenta autenticada.
No hay pasarela de pago conectada: el pedido se registra pendiente y el pago
debe confirmarse después desde el panel.
Al cancelar o eliminar un pedido creado por el checkout, el panel devuelve sus
unidades al stock; también ajusta la reserva al modificar sus detalles.

## Verificar

```bash
python manage.py check
python manage.py showmigrations tienda
```

La explicación de las consultas se encuentra en [la guía de Evaluación 3](docs/evaluaciones/GUIA_EVALUACION_3.md).

## API REST y frontend React (Evaluación 4)

La interfaz de gestión está en `/gestion/`, con CRUD de productos y traspasos.
Usa JWT y `/api/v0/`. Los servicios para SoundShop CL están en `/api/v1/`.
El frontend se compila con `cd frontend && npm ci && npm run build`; después
Django lo sirve en el mismo puerto durante el desarrollo.

La instalación, permisos, ejemplos JSON, configuración de red y flujo entre
sucursales se explican en [la guía de API](docs/api/GUIA_API_E4.md).
El [registro de IA](docs/api/REGISTRO_IA_E4.md) documenta el apoyo y su validación.

## Organización del repositorio

```text
sinewave/             Configuración Django y rutas principales
api/
  views/              API interna v0 y externa v1
  services/           Cliente SoundShop y operaciones de traspaso
  tests/              Pruebas de API, cliente y contrato HTTP local
  migrations/         Esquema de las tablas de integración
tienda/               Tienda, panel, modelos, plantillas y recursos estáticos
frontend/src/
  pages/              Login, inventario, traspasos y catálogo SoundShop
  components/         Componentes compartidos
  services/           Cliente HTTP y renovación de JWT
  styles/             Estilos de la aplicación
  tests/              Pruebas del cliente HTTP
  utils/              Formatos de presentación
docs/
  api/                Guía de integración y registro de apoyo de IA
  evaluaciones/       Guía de Evaluación 3 y revisión de la rúbrica E4
  consultas/          Demostración de consultas ORM
  diagramas/          Diagramas editables de base de datos y flujo
  entrega/            Excel de endpoints internos y externos
  evidencias/         Resultados y capturas de pruebas
  archivo/            Documentación histórica y originales de diseño
backups/              Respaldo SQLite local, excluido de Git
```

El [informe de revisión de la rúbrica](docs/evaluaciones/REVISION_RUBRICA_E4.md)
distingue las comprobaciones locales de la integración y entrega pendientes.
La [matriz Excel](docs/entrega/Sinewave_API_E4.xlsx) documenta los endpoints.
`.mysql-data`, `.venv`, `frontend/node_modules` y `frontend/dist` contienen datos
o dependencias locales necesarias para ejecutar el proyecto y se excluyen de Git.
