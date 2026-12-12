# Registro de apoyo de IA en Evaluación 4

Fecha: 12 de diciembre de 2026. Herramienta: Codex, utilizada en esta sesión.

## Solicitud y material revisado

Se pidió implementar una API RESTful con JWT sobre el proyecto Django existente,
conservar MySQL y permitir intercambio con SoundShop CL. Se revisaron el caso
PDF, la pauta Excel, la plantilla CRUD v0 y el contrato DOCX de integración.
El PDF recibido no mostraba un resaltado amarillo identificable en las páginas
de Sucursal. Se tomó el contrato explícito de SoundShop para concretar el flujo
entre sucursales y la pauta para incluir React, documentación y pruebas.

## Sugerencias aplicadas y comprobación

| Apoyo de Codex | Decisión aplicada | Cómo se verificó |
| --- | --- | --- |
| Separar API interna y externa | Rutas v0/v1 y perfiles internos/externos independientes | Pruebas 401/403, inicio de sesión y bloqueo del acceso web externo |
| Usar DRF y Simple JWT | Serializers, vistas, Bearer, refresh rotado y blacklist | Login, refresh, revocación y access vencido en la suite |
| Evitar exponer credenciales | Variables de entorno y archivo local ignorado | Cuenta externa sin staff, claves fuera del repositorio y capturas sin claves |
| Proteger inventario | Transacciones, bloqueo de filas y estados de traspaso | Dos solicitudes sobre stock limitado, despacho y recepción repetidos |
| Manejar fallos externos | Timeout, validación de JSON y reintento único ante 401 | Respuestas simuladas 401/403, timeout y formato inválido |
| Incluir UI para la pauta | React para CRUD, catálogo externo y traspasos | Compilación y prueba de navegador sobre base temporal |

## Recomendaciones evaluadas críticamente

No se implementó un JWT casero: se usó Simple JWT. No se concedió acceso al panel
a una cuenta externa. No se repiten automáticamente POST ante timeout, porque
el contrato no evita duplicados de creación. No se sobrescribió la base previa,
ni se declararon como realizadas pruebas con el computador del compañero.

La revisión automática rechazó una propuesta inicial de prueba de interfaz
porque la cuenta de personal temporal no tenía limpieza garantizada en la base
activa. Se sustituyó por una prueba sobre base aislada con limpieza en `finally`.

## Fuentes técnicas contrastadas

- DRF, serializers: https://www.django-rest-framework.org/api-guide/serializers/
- DRF, permisos: https://www.django-rest-framework.org/api-guide/permissions/
- DRF, ViewSets: https://www.django-rest-framework.org/api-guide/viewsets/
- Simple JWT, configuración: https://django-rest-framework-simplejwt.readthedocs.io/en/stable/settings.html
- Simple JWT, blacklist: https://django-rest-framework-simplejwt.readthedocs.io/en/stable/blacklist_app.html

## Evidencia y pendientes

El código y las pruebas muestran el resultado del apoyo. Las evidencias de esta
sesión están en `docs/evidencias/`. El repositorio de entrega es
https://github.com/mariajesus-io/sinewave. Quedan por registrar el intercambio real
con SoundShop y la defensa individual. Este registro
no atribuye al estudiante una defensa ni pruebas de red que todavía no hizo.
