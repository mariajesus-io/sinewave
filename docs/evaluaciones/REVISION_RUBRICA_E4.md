# Revisión de la rúbrica de Evaluación 4

Revisión del 12 de diciembre de 2026 contra los 20 indicadores de la hoja «Escala de apreciacion» de `E4_Escala_Apreciacion_Unidad_4_API_RESTful.xlsx`, celdas D12:D31.

Quince indicadores se comprobaron localmente. Los indicadores 7 y 17 tienen implementación y pruebas locales, pero requieren comprobar el servidor real de SoundShop. Los indicadores 18, 19 y 20 requieren completar la demostración entre proyectos, las evidencias externas de la entrega y la defensa individual. No se asigna una nota ni se registran esas actividades como realizadas.

| N.º | Indicador de la rúbrica | Resultado de la revisión | Evidencia y acción pendiente |
| --- | --- | --- | --- |
| 1 | Configura Django REST Framework en el proyecto, incluyendo aplicaciones, ajustes y dependencias necesarias para ejecutar servicios RESTful. | Comprobado localmente | `requirements.txt`, `sinewave/settings.py`; comprobación Django sin errores. |
| 2 | Define y diferencia correctamente las rutas de la API interna /api/v0/ y la API externa /api/v1/, conectándolas con las vistas correspondientes. | Comprobado localmente | `sinewave/urls.py`, `api/urls_v0.py`, `api/urls_v1.py`; rutas verificadas en pruebas. |
| 3 | Implementa serializers, vistas y acceso a modelos mediante Django ORM para consultar, validar y persistir datos de ambas versiones de API. | Comprobado localmente | `api/serializers.py`, `api/views/`, modelos y consultas ORM; persistencia comprobada en MySQL. |
| 4 | Implementa un inicio de sesión funcional que emite JWT y permite autenticar a los usuarios del frontend React o Android. | Comprobado localmente | `api/auth.py`; login, refresh rotado y logout verificados. |
| 5 | El frontend consume /api/v0/ incluyendo el token JWT Bearer en solicitudes protegidas y respeta las restricciones de acceso. | Comprobado localmente | `frontend/src/services/api.js`; Bearer y renovación verificados con cinco pruebas del cliente. |
| 6 | Protege los endpoints publicados en /api/v1/ con validación de JWT y permisos adecuados para cada sistema cliente externo. | Comprobado localmente | `api/permissions.py`; 401 sin token, 403 por rol y 404 para solicitudes ajenas. |
| 7 | Consume servicios de /api/v1/ del compañero utilizando JWT Bearer y controla correctamente respuestas de autenticación o permisos (401/403). | Implementado; falta SoundShop real | `api/services/soundshop.py`; reintento único 401, bloqueo 403 y contrato HTTP local. Falta servidor real del compañero. |
| 8 | Los endpoints /api/v0/ entregan JSON válido y coherente para las operaciones CRUD de la entidad principal del proyecto. | Comprobado localmente | `api/views/v0.py`; GET, POST, PUT, PATCH y DELETE con persistencia y JSON válido. |
| 9 | Los servicios GET publicados en /api/v1/ responden JSON con información real, filtrada o consultada desde la base de datos. | Comprobado localmente | `api/views/v1.py`; consultas por nombre/código, productos activos y stock real. |
| 10 | Los servicios POST publicados en /api/v1/ reciben JSON, validan sus campos, registran la operación y devuelven una respuesta JSON identificable. | Comprobado localmente | Solicitudes y confirmaciones validadas y persistidas; IDs y estados verificables. |
| 11 | Utiliza códigos HTTP y mensajes JSON apropiados para éxito, datos inválidos, recursos inexistentes y solicitudes no autorizadas. | Comprobado localmente | Pruebas de 200/201/204/400/401/403/404/409/502, logout malformado y límites de stock. |
| 12 | La aplicación React o Android está conectada a /api/v0/ y permite listar y consultar registros reales desde Django. | Comprobado localmente | React consultó la API y mostró los datos en Chromium con una base temporal. |
| 13 | La aplicación React o Android permite crear, modificar y eliminar registros mediante /api/v0/, verificando la persistencia de los cambios. | Comprobado localmente | CRUD, edición completa y stock parcial, eliminación y persistencia en las pruebas. |
| 14 | El frontend presenta el resultado de las operaciones y gestiona errores de solicitud, permisos y vencimiento de sesión. | Comprobado localmente | Mensajes de éxito, errores por campos, red, 403 y refresh vencido; logout con access vencido. |
| 15 | Publica al menos tres servicios API REST /api/v1/ operativos para ser consumidos por el proyecto de un compañero. | Comprobado localmente | Cuatro operaciones de negocio: disponibilidad, solicitud, estado y confirmación; además de token/refresh. |
| 16 | Los servicios publicados /api/v1/ realizan acciones reales del negocio (GET y POST), con validaciones y datos persistentes cuando corresponde. | Comprobado localmente | Despacho y recepción cambian stock en transacciones con bloqueo; repetición sin duplicar unidades. |
| 17 | Desde su propio Django consume al menos tres servicios /api/v1/ del proyecto de un compañero mediante solicitudes autenticadas. | Implementado; falta SoundShop real | Cliente implementado para cuatro operaciones; se prueba por HTTP local y con respuestas simuladas. Falta SoundShop real. |
| 18 | Demuestra un flujo de integración acordado en ambos sentidos: su proyecto provee servicios y utiliza respuestas externas en funcionalidades reales. | Demostración entre proyectos pendiente | Flujo completo verificado por HTTP en entorno local. Falta demostrarlo entre los dos proyectos independientes. |
| 19 | Entrega en GitHub backend y frontend, Excel de endpoints internos/externos con ejemplos JSON, evidencias de flujos y registro del uso de IA. | Entrega documentada; evidencia externa pendiente | Backend/frontend, Excel, capturas y registro de IA presentes. Repositorio de entrega: https://github.com/mariajesus-io/sinewave. Falta adjuntar la evidencia de la integración con SoundShop real. |
| 20 | Ejecuta y defiende individualmente la API /api/v0/, la integración /api/v1/ y el código implementado, explicando JWT, ORM y decisiones técnicas. | Defensa individual pendiente | Guía técnica y pasos de defensa disponibles; la ejecución y explicación individual corresponden al estudiante. |

## Verificación ejecutada

- 37 pruebas de Django aprobadas con MySQL/MariaDB: tienda, API, permisos, inventario, errores del cliente y contrato por HTTP real contra un proveedor local.
- Cinco pruebas del servicio HTTP de React aprobadas.
- Compilación de React correcta y verificación del CRUD en Chromium sobre una base temporal, eliminada al terminar.
- `manage.py check --database default` sin errores; sin migraciones pendientes de generar.
- Rutas, referencias de documentación y organización de archivos revisadas.

El proveedor de la prueba HTTP local corre en el mismo entorno de pruebas y utiliza el mismo contrato. Esta prueba no establece comunicación con el computador ni con el proyecto independiente del compañero.

## Archivos de entrega

- [Excel de endpoints, pruebas y pauta](../entrega/Sinewave_API_E4.xlsx).
- [Guía de API y demostración](../api/GUIA_API_E4.md).
- [Registro de apoyo de IA](../api/REGISTRO_IA_E4.md).
- [Resultados de pruebas](../evidencias/verificacion-local.txt) y capturas en `docs/evidencias/`.

## Pasos que faltan con el compañero

1. Configurar la URL y las credenciales reales de SoundShop; acordar un SKU común.
2. Probar y capturar consulta de stock, solicitud, despacho, estado y recepción en ambos sentidos, mostrando IDs y stock antes/después.
3. Incorporar las evidencias del intercambio real al repositorio de entrega: https://github.com/mariajesus-io/sinewave. El backend, frontend, Excel y evidencias locales se incluyen en la misma entrega.
4. Ejecutar la demostración individual y explicar JWT, serializers, ORM, transacciones y cliente HTTP.
