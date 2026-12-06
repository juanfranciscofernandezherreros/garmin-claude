# Cómo comprobarlo: La política de Git se cumple sola

Todo en repositorios temporales de la carpeta de trabajo de la sesión, salvo el paso 5. Nada toca Garmin ni Supabase.

## 1. Hooks de Git (SC-001)

Repositorio temporal con `.githooks/` copiado y `core.hooksPath .githooks`:

| Caso | Esperado |
|---|---|
| Commit en `main` | Rechazado |
| Commit en `claude/prueba` | Rechazado |
| Commit en `fix/0081-algo` con `arreglo del menú` | Rechazado |
| Commit en `fix/0081-algo` con `fix(0082): …` | Rechazado |
| `git push` a `main` (remoto local de prueba) | Rechazado |
| Commit en `fix/0081-algo` con `fix(0081): arreglo del menú` | Pasa |
| Commit en `fix/errata-titulo` con `fix: errata del título` | Pasa |
| Push de `fix/0081-algo` y de una etiqueta | Pasa |

## 2. Hook de Claude Code (SC-002)

Llamar a `.claude/hooks/rama-del-cambio.sh` con la entrada JSON de `Write`:

- Fichero del repositorio temporal en rama `main` → código 2 y motivo.
- El mismo en `feature/0081-algo` → 0.
- Fichero fuera de cualquier repositorio → 0. Fichero ignorado por git → 0.

## 3. `comprobar.py git` (SC-003)

`comprobar.git(<repo temporal>)`: error con `core.hooksPath` sin poner, con un commit mal escrito en la rama, con un merge en `main` sin etiqueta y con un hook cuya expresión no coincide; OK con todo correcto.

## 4. Extensión de Spec Kit (SC-004)

En una copia temporal con la extensión, `HEAD` en `main` y `GIT_BRANCH_NAME=docs/0081-prueba`: el script de la extensión crea `docs/0081-prueba` y el de Spec Kit, `specs/0081-prueba/`.

## 5. En el proyecto (SC-003 y SC-005)

Tras integrar y activar los hooks, en la carpeta principal:

```powershell
.\.venv\Scripts\python.exe comprobar.py specs
```

**Esperado**: `specs`, `reglas`, `docs` y `git` en OK. Y `build_dashboard.py` sin sincronizar en OK.
