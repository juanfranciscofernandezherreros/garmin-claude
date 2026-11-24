# Backlog — 0001

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Reglas para el skill `cambio-sdd` y los skills de Garmin, si se quieren separar de `CLAUDE.md` | Diseño de 0001 | baja | descartado (spec 0021): el proceso ya es una regla que se aplica siempre (`sdd.md`) y lo importante de los skills de Garmin (no escribir sin confirmación, `--ejecutar`, pausas) está en `python.md`; otra regla lo repetiría |
| B2 | Revisar si `specs/` necesita su propia regla de formato | Diseño de 0001 | baja | descartado (spec 0021): el formato ya lo fijan `specs/_plantilla/`, la regla `sdd.md` y `comprobar.py specs`, que lo comprueba en cada cierre |
| B3 | La regla `python.md` (`**/*.py`) también se aplica a los ficheros de `.venv`. Excluirlos si Claude Code lo permite, o acotar el patrón | Verificación de CA2 en 0001 | media | hecho (spec 0011, T3) |

## Revisión al cierre

- **Fecha:** 2026-11-24 (revisada de nuevo con la spec 0004).
- **Resultado:** ningún ítem se ha resuelto. Los tres siguen `pendiente`.
- **Actualización 2026-11-24 (spec 0021):** B1 y B2 → `descartado` con su motivo; B3 ya estaba `hecho (spec 0011, T3)`. No quedan ítems pendientes en esta spec.
