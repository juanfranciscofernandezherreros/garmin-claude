# Investigación técnica — Spec 0084

## Decisiones

| ID | Decisión | Motivo |
|---|---|---|
| D001 | Reutilizar `comprobar.py` como punto de entrada del validador | Mantiene las comprobaciones en una herramienta existente. |
| D002 | Usar Markdown versionado para `handoff.md` | Es portable entre Codex y Claude y no requiere servicios nuevos. |
| D003 | Consultar Git directamente para rama, estado y worktrees | Permite detectar discrepancias antes de editar. |
| D004 | Mantener el avance manual y exigir aprobación humana | Evita introducir un orquestador fuera de alcance. |

## Preguntas resueltas

- **Formato**: Markdown con campos y tablas legibles; el validador comprobará los campos obligatorios.
- **Estados**: los siete estados definidos en `plan.md`.
- **Copia oficial**: ruta absoluta registrada en el handoff y contrastada con la copia actual.
- **Pruebas**: repositorio/copia temporal sin credenciales ni datos de salud.

## Riesgos técnicos

- Los worktrees pueden tener configuraciones locales distintas; se validará `core.hooksPath` en la copia activa.
- Las comprobaciones de texto no sustituyen los hooks ni la revisión humana; se documentará esa limitación.
- El validador debe devolver errores accionables y no modificar el repositorio.
