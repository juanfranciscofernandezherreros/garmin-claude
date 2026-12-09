# 0035 — Menú inferior en la app nativa (SDD)

- **Estado:** sustituida (retirada por la spec 0095)
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** `android/app/src/main/java/com/misentrenamientos/nativa/ui/App.kt`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

En la app nativa el menú está arriba (☰), como en la de Cordova. En una app nativa de Android el usuario lo quiere abajo.

## Objetivo

Barra de navegación inferior en la app nativa, con las siete secciones accesibles. La app de Cordova no cambia.

## Alcance

**Incluye:**
- Barra inferior de Material 3 con Hoy, Agenda, Forma, Actividad y «Más»; «Más» abre una hoja inferior con Resumen, Plan y Nutrición. Con una de esas tres abierta, «Más» queda marcado.
- La barra superior se queda solo con el título (sin ☰).

**No incluye:**
- Cambiar el menú de la app de Cordova ni del dashboard web.

## Criterios de aceptación

- [x] CA1 — Las siete secciones se abren desde la barra inferior (cinco directas y tres desde «Más»), en el móvil.
- [x] CA2 — «Atrás» cierra las fichas y vuelve a Hoy como antes; `comprobar.py android` sigue con 42 de 42.
- [x] CA3 — `comprobar.py reglas`, `specs` y `docs` OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». (Fijo en todas las specs.)

## Diseño

Siete destinos no caben con nombre legible en una barra inferior (Material recomienda 3–5). Se dejan abajo las cuatro que más se consultan en el móvil y «Más» con las otras tres, en una `ModalBottomSheet`.

## Riesgos y datos sensibles

Ninguno nuevo: solo cambia la navegación.

## Verificación

En el móvil: pulsar cada destino de la barra y de «Más»; «atrás» desde una ficha y desde una sección.

## Registro de cambios de la spec

- 2026-11-25 — creada y aprobada en el chat («quiero el menú en la parte inferior si es la aplicación nativa»; «vamos a probar cómo queda»). Se prueba la opción de cinco destinos con «Más».
- 2026-11-25 — probada en el móvil y aceptada («sí, así vale»). Cerrada.
- 2026-12-09 — retirada por la spec 0095: la aplicación que describe se eliminó del producto; esta spec se conserva como historia sin reescribir.
