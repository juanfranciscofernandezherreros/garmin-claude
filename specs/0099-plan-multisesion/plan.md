# Plan de implementación: varias sesiones diarias en PLAN

**Estado**: aprobado por el propietario el 2026-12-13 junto con T001–T020. Implementación autorizada para Claude Code según [handoff.md](handoff.md).
**Rama**: feature/0099-plan-multisesion
**Spec**: [0099](spec.md)

## Resumen

Mantener el plan base y añadir un registro duradero por sesión confirmada. La reserva guarda la versión editada antes de cualquier envío. La vista diaria combina las previsiones base, las publicaciones y las actividades realizadas. Solo la confirmación de programación incorpora una publicación al conjunto previsto.

## Contexto técnico (Technical Context)

Python, FastAPI, Pydantic, pg8000 y PostgreSQL local. React, TypeScript y TanStack Query. Sin dependencias nuevas. Contrato aditivo de vistas y actualización coordinada de OpenAPI y tipos. Agrupar por fecha en una pasada, sin consultas individuales por día. Cargar detalles desde la base local, sin peticiones a Garmin al navegar.

## Comprobación de la constitución (Constitution Check)

Revisión documental de los principios I–IX. La combinación diaria conserva el objetivo de media, ritmos, nutrición y kilómetros semanales. Datos por usuario y SQL solo en repositorios. Confirmación previa a la escritura, sin automatismos. Interfaz única, accesible y en español. Git en la rama del cambio. Codex diseña y Claude implementa tras aprobación. Riesgo crítico por persistencia y escritura externa. Las verificaciones quedan pendientes de orden expresa del propietario. Ingeniería inversa solo a petición. Ninguna integración autorizada.

## Estructura

### Documentación (de este cambio)

[Decisiones](research.md), [modelo](data-model.md), [contrato](contracts/vistas.md), [escenarios](quickstart.md) y [tareas](tasks.md).

### Código (raíz del repositorio)

1. Añadir migración y esquema en backend/db. En repositories/entrenamientos_pdf.py coordinar reserva y detalle duradero en una transacción. Mantener training_plan.py como acceso al plan base y a la lectura de sesiones adicionales. No extender la clave diaria de garmin.plan.
2. En services/publicacion_entrenamiento.py enviar la revisión persistida. Confirmar cada transición con escrituras locales breves, sin retener bloqueos durante la red. Recuperar por clave aun tras caducar la importación.
3. En services/dashboard_service.py y vistas_service.py propagar las sesiones a proyeccion_vistas.py por un canal tipado de la instantánea. Evitar que el esquema intermedio descarte los campos. Actualizar repositories/huella.py y dashboard_cache.py. Mantener compatibles las vistas antiguas.
4. En domain/calculations centralizar agrupación, cumplimiento y selección de Hoy. Mantener dia_plan para previsión base y nutrición. Usar la misma colección diaria en Agenda y PLAN.
5. En frontend/src actualizar la consulta compartida tras publicar o reprogramar. Abrir la lista diaria antes de elegir una ficha cuando haya varios elementos. Mantener los enlaces por fecha.
6. Desplegar primero esquema aditivo, después backend y frontend coordinados. Para revertir, detener nuevas publicaciones, volver al código anterior y conservar los datos duraderos. Nunca repetir llamadas remotas como parte del despliegue.

## Seguimiento de la complejidad

No hay transacción distribuida con Garmin. Registrar la fase antes de cada llamada y conservar incertidumbre ante interrupción. Evitar confundir la creación confirmada con un calendario confirmado. No reproducir respuestas externas ni guardar el PDF.
