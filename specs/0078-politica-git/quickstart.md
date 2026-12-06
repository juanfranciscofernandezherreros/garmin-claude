# Cómo comprobarlo: Política de Git en la constitución

Con el Python del `.venv` de la carpeta principal. Nada sincroniza con Garmin ni escribe en Supabase.

## 1. Constitución (SC-001)

Leer `.specify/memory/constitution.md`:

- Los principios I–VII siguen con el mismo sentido (el III remite al VIII para los commits).
- Hay un principio VIII con las 18 reglas (adaptadas con las decisiones del usuario) y el flujo de 13 pasos.
- Versión 1.1.0, último cambio 2026-12-06 e informe de sincronización arriba.
- `grep -n "\[[A-Z_]*\]" .specify/memory/constitution.md` no encuentra nada.

## 2. Lectura cruzada (SC-002)

```powershell
git grep -n -i -E "commit|push|rama|etiqueta" -- CLAUDE.md .claude/rules .claude/skills .specify/memory .specify/templates/overrides
```

**Esperado**: ninguna línea que siga prohibiendo los commits sin pedirlos ni que permita push, merge o etiquetas sin autorización; todas las que hablan de ramas, mensajes o etiquetas dicen lo mismo que `git.md`.

## 3. Comprobaciones (SC-003)

```powershell
C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py specs
```

**Esperado**: `specs`, `reglas` y `docs` en OK (`docs` exige que la ingeniería inversa nombre la regla `git.md`).

## 4. Sin código (SC-004)

```powershell
git diff --stat main -- "*.py" "*.js" "*.bat" "*.kt" "*.mc"
```

**Esperado**: vacío. Y `build_dashboard.py` sin sincronizar con plan, coherencia, dashboard, navegador y servidor en OK.

## 5. El propio cambio (SC-005)

```powershell
git branch --show-current
git log --oneline main..
```

**Esperado**: rama `docs/0078-politica-git` y commits con formato `tipo(0078): …` hechos durante la implementación. Tras el «pásalo»: `git tag --list "v2026.12.06-*"` en la carpeta principal enseña la etiqueta sobre el merge.
