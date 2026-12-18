# Plan de implementación: Lanzadores en Python y textos de la nube

**Carpeta**: `specs/0108-lanzadores-python/` | **Fecha**: 2026-12-18 | **Spec**: [spec.md](spec.md)

## Resumen

- **Textos**: `frontend/src/api/errors.ts` exporta `sinPrograma()` que elige el texto por `window.location.protocol` (https = nube); `client.ts` y `errors.ts` lo usan. El aviso de `capabilities.reiniciar` de `AppLayout.tsx` usa `conSesion`, que ya existe.
- **Lanzadores**: un módulo común `lanzador.py` en la raíz con `asegurar_venv()` (si `sys.executable` no es el del `.venv`, `os.execv` con él; sin `.venv`, mensaje y salida 1) y `ejecutar(paso)`. Los tres `.py` lo usan; `sincronizar.py` redirige la salida a `sync_output.log`.
- **Procesos**: `servidor_local.sobrantes` reconoce `abrir_dashboard.py` en vez de `abrir dashboard.bat`.
- **Reglas y pruebas**: `lanzadores.md` cubre los `.py` de la raíz por nombre; `frontend/tests/test_lanzadores_bat.py` pasa a `test_lanzadores.py` y deja de ser solo de Windows.
- **Lambda**: tras el merge autorizado, en CloudShell: copia del código actual, clave de despliegue temporal de solo lectura (la confirma el propietario en GitHub), clonar `main`, `infra/construir.py`, `aws lambda update-function-code`, comprobar registros, borrar la clave.

## Comprobación de la constitución

- **II. Privacidad**: cumple; sin datos nuevos, sin `.env` en salidas; clave de GitHub temporal y de solo lectura.
- **III. Decide el usuario**: cumple; decisiones suyas; despliegue con su autorización.
- **VI. Una interfaz conectada**: cumple; la web solo cambia textos.
- **VII. Verificado**: pruebas de Vitest y de lanzadores; registro en `ARQUITECTURA.md`, `CHANGELOG.md` y `docs/criterios.md`.
- **VIII. Git**: rama `fix/0108-lanzadores-python`; push, PR y merge solo con autorización.

## Ficheros

```text
abrir_dashboard.py, actualizar_dashboard.py, sincronizar.py, lanzador.py   # nuevos (raíz)
Abrir dashboard.bat, Actualizar dashboard.bat, run_sync.bat                 # borrados
frontend/src/api/errors.ts, client.ts, components/layout/AppLayout.tsx (+ prueba)
backend/app/cli/servidor_local.py, backend/app/cli/dashboard_al_dia.py (texto)
.claude/rules/lanzadores.md, comprobar.py (reglas), frontend/tests/test_lanzadores.py
README.md, CLAUDE.md, ARQUITECTURA.md, CHANGELOG.md, docs/ (criterios, ficheros, generar)
```
