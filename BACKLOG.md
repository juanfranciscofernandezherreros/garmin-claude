# Backlog del proyecto

Todos los pendientes abiertos, vengan de la spec que vengan. Cuando se cierra una spec, sus ítems abiertos se añaden aquí (ver [specs/README.md](specs/README.md)).

**Estados:** `pendiente` · `en spec NNNN` (alguien lo está resolviendo) · `hecho` (con la spec que lo resolvió) · `descartado` (con motivo).

Al abrir una spec que resuelve un ítem, cámbialo a `en spec NNNN`. Al cerrarla, a `hecho`.

## Abiertos

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| BL-006 | Sacar el plan de entrenamiento de `build_dashboard.py` a un fichero de datos (JSON) editable sin tocar código | Propuesta del 2026-11-24 | alta | pendiente |
| BL-007 | Comprobación automática tras generar el dashboard: sin declaraciones duplicadas en el `<script>` y todas las pestañas con contenido | Propuesta del 2026-11-24 | alta | pendiente |
| BL-008 | Optimizar el diseño: jerarquía de la pestaña Hoy, densidad de la Agenda en móvil y consistencia de colores. Empezar revisando capturas | Propuesta del 2026-11-24 (usuario) | media | pendiente |
| BL-009 | Cambiar las listas leídas por posición (`PL.health`, `PL.stats`, `PL.weeks`…) por objetos con nombre | Propuesta del 2026-11-24 | media | pendiente |
| BL-003 | La regla `python.md` (`**/*.py`) también se aplica a `.venv`. Excluirlo si Claude Code lo permite, o acotar el patrón | 0001/B3 | media | pendiente |
| BL-005 | Extraer las funciones repetidas de los scripts de entrenamientos (login, rango de ritmo, pasos) a un módulo común | 0002/B2 | media | pendiente |
| BL-001 | Reglas para el skill `cambio-sdd` y los skills de Garmin, si se quieren separar de `CLAUDE.md` | 0001/B1 | baja | pendiente |
| BL-002 | Revisar si `specs/` necesita su propia regla de formato | 0001/B2 | baja | pendiente |
| BL-004 | Decidir si `assign_novablast.py` (material) pasa a `scripts/material/` y a git | 0002/B1 | baja | pendiente |
| BL-010 | Comprobar automáticamente que el backlog de una spec tiene «Revisión al cierre» antes de cerrarla | 0003/B1 | baja | pendiente |

## Cerrados

| ID | Pendiente | Origen | Estado |
|---|---|---|---|
| — | — | — | — |

## Reglas

- Ordena los abiertos por prioridad (alta, media, baja).
- Un ID global no se reutiliza nunca.
- Cuando un ítem se cierra, se mueve a «Cerrados» con su estado final.
- Sin datos personales concretos.
