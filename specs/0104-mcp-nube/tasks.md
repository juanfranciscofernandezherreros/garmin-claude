# Tareas: conector MCP de producción

**Spec**: [spec.md](spec.md) · **Plan**: [plan.md](plan.md)

## Formato: `[ID] [P?] [Historia] Descripción`

## Fase 1: Base

- [X] T001 Sacar la invocación de la Lambda a `app/_lib/panel.mjs` y usarla en `app/api/v1/[...path]/route.js`
- [X] T002 Enmendar la constitución (10.0.0), `privacidad.md` y `CLAUDE.md` con las decisiones M1, M2 y M3

## Fase 2: Historia 1 - Preguntar a Claude o a Codex por mis datos de la nube (P1) 🎯

- [X] T003 [H1] Protocolo y herramientas en `app/_lib/mcp.mjs` (FR-001, FR-003, FR-004)
- [X] T004 [H1] Pruebas en `app/_lib/mcp.test.mjs`: initialize, tools/list, tools/call, errores y límites
- [X] T005 [H1] `app/mcp/route.js`: token, `Origin`, tamaño y respuesta HTTP (FR-002, FR-005)
- [X] T006 [H1] `infra/README.md`: el secreto y la configuración en Claude Code y Codex (FR-006)
- [X] T007 [H1] Desplegar la web y probar con `curl` (SC-001, SC-002) y en Claude Code y Codex (SC-003)

## Fase N: Registro y cierre (fija)

- [X] T008 Comprobaciones que toque el cambio (el propietario pidió saltar la batería completa: se dice qué no se pasa)
- [X] T009 `ARQUITECTURA.md` y `CHANGELOG.md`
- [X] T010 `docs/criterios.md` (SC-001 a SC-003), `docs/fuente/historial.json` y `python docs/generar.py` (no genera: faltan en `ficheros.json` las descripciones de los ficheros de la 0103 y de esta; se completa al cerrar la 0103, sin bloquear según la spec 0099)
- [X] T011 Pendientes revisados; `**Estado**: cerrada` y línea de cierre en el registro de la spec

## Dependencias y orden

T001 → T003 → T004 → T005 → T006 → T007; T002 en paralelo; cierre al final.
