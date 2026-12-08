# Lista de comprobación de requisitos: Backend único con API y base local

**Objetivo**: Revisar que la especificación cubra el alcance, el almacenamiento local exclusivo, el uso de la API y la continuidad del producto.
**Creada**: 2026-12-08
**Cambio**: ../spec.md

## Calidad del contenido

- [x] Los requisitos se centran en lo que necesita el usuario; API y PostgreSQL local son restricciones expresas del propietario.
- [x] Se conserva la organización de secciones obligatorias y la redacción del proyecto.
- [x] Los escenarios cubren dashboard, persistencia, sincronización y mantenimiento.

## Completitud de los requisitos

- [x] No quedan marcadores [NEEDS CLARIFICATION]; se aplican las decisiones explícitas del usuario y las restricciones de la constitución.
- [x] Los requisitos son comprobables y sin destinos de base alternativos.
- [x] Los criterios de éxito son verificables.
- [x] Se cubren errores de PostgreSQL, rutas de Notas, sync y apps offline.
- [x] El alcance distingue funcionalidad de producto, herramientas de desarrollo y escrituras manuales a Garmin.
- [x] Se registran supuestos, límites y datos sensibles.

## Preparación

- [x] Cada historia tiene escenarios de aceptación.
- [x] Las historias incluyen funciones centrales del dashboard y de las apps.
- [x] Las escrituras a Garmin quedan subordinadas a la confirmación requerida por la constitución.
- [x] La spec no autoriza implementación hasta que el usuario apruebe spec y plan.

## Notas

- [x] Supabase no es una opción activa ni una migración de datos; las menciones históricas cerradas no se reescriben.
- [x] No se consultaron .env, credenciales, datos locales ni la base real.
