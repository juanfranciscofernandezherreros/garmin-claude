# Handoff de la spec 0088

- **Spec**: 0088-base-datos-local
- **Rama**: feature/0088-base-datos-local-v2
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: T001–T006, corrección 1 (P1–P2) y corrección 2 (P3, rama sin commits 0087)
- **Siguiente tarea autorizada**: reauditoría independiente (ciclo 2) del commit base
- **Commit base**: 7848cdeee2f10280cc4477f77200190a13d89bfe
- **Aprobaciones**: spec y plan aprobados por el propietario el 2026-12-07; el propietario autoriza rehacer la rama sin los commits 0087 y etiquetar dddbed9
- **Comprobaciones**: ver «Corrección 2»
- **Bloqueos**: ninguno
- **Auditoría**: ciclo 2, `audit.md`, commit auditado `7848cdeee2f10280cc4477f77200190a13d89bfe`, veredicto `APROBADA`; `comprobar.py ci` 14/14 obligatorias en OK.
- **Fecha**: 2026-12-07

## Correcciones de la auditoría

- **P1** (commit base): el commit de implementación sigue siendo c1538d8 (T006) y no se cambia el historial. La corrección añade c7f1c6d sobre él; este handoff declara c7f1c6d como el commit a reauditar, de modo que `audit.md` y `handoff.md` apunten al mismo. Desde c1538d8 solo cambian `ARQUITECTURA.md`, `docs/ingenieria-inversa.html`, `tasks.md`, `handoff.md` y `audit.md`.
- **P2** (arquitectura): `ARQUITECTURA.md` ya no da Supabase como único destino: diagrama, inventario (`garmin_sync.py`, `backfill_stats.py`, `datos_dashboard.py`, `plan_bd.py`, `datos_bd.py`, `notas_local.py`, `db/esquema_supabase.sql`, `comprobar.py`), sincronización, generación y plan dicen «la base elegida en `.env` (Supabase o PostgreSQL local)». Documentación regenerada; criterios 0087 y 0088 ya estaban en `docs/criterios.md`.
- **P3** (CI): repetida la matriz; solo falla `git`, por los bloqueos de arriba. No se ha usado `--no-verify`, `reset`, `rebase` ni reescritura.

## Corrección 2 (P3)

- **Commits (0087)**: la rama nueva `feature/0088-base-datos-local-v2` sale de `origin/main` (dddbed9). Un commit, `9b1ef11 docs(0088): incorporar la spec 0087 sustituida`, trae `specs/0087-base-datos-local/` tal como quedó en 2d0215c; encima, los 22 commits de la 0088 copiados en orden con sus mensajes. El árbol final es idéntico al de `feature/0088-base-datos-local` (`git diff` vacío), que se conserva sin tocar. El commit base añade sobre el equivalente de c7f1c6d (4caa754) solo `docs/ingenieria-inversa.html` regenerado, porque incluye los identificadores de los commits.
- **`core.hooksPath`**: en la copia oficial es `.githooks` (`.git/config`). La ruta absoluta solo existía en el `config.worktree` de la copia de trabajo de Claude Code; no era un problema de la rama.
- **dddbed9**: etiqueta anotada `v2026.12.07-4` creada y subida con permiso del propietario.
