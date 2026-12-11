# Guía de ejecución — A-medicion-fiable

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Antes de implementar

En copia real comprobar rama, HEAD, cambios ajenos, hooks, dos aprobaciones, número y dependencias; leer [arranque común](../ARRANQUE.md). Resolver rutas: frontend/tests/lib/servidor_fixtures.py, frontend/tests/lib/navegador.cjs, frontend/tests/performance/benchmark.cjs, backend/tests/performance/auditoria/medidas.py, arranque.py, test_medidas.py, test_arranque.py, frontend/montaje.py. No leer .env, .garmin_tokens, data/, ni base real. Preparar fixtures, PostgreSQL efímero y puertos propios si aplica; no sincronizar Garmin. Si no se acredita aislamiento, no ejecutar.

## Implementación

Usar tasks.md aprobado y preparar todos los tests. Registrar progreso sin [X] antes de verificar; commits coherentes con hooks. No ejecutar baterías por tarea. Guardas y diagnósticos previos imprescindibles siguen activos.

## Verificación final del bloque

test_medidas/test_arranque/test_aislamiento, smoke; benchmark histórico `node frontend/tests/performance/benchmark.cjs --json <salida-temporal>` solo tras aislar también compilación. Navegador ausente, puertos ocupados, fallo build, JSON, hashes de artefactos preexistentes idénticos. Capa arranque y repetición nueva; no repetir evidencia histórica.

Comandos comunes existentes, desde raíz y con intérprete real del proyecto (si worktree no tiene .venv, usar el de la copia principal verificado):

```powershell
$env:PYTHONPATH = "$PWD;$PWD\backend"
.\.venv\Scripts\python.exe comprobar.py coherencia ci/plan_ficticio.json
npm --prefix frontend run api:check
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend run format:check
npm --prefix frontend run test
npm --prefix frontend run build
npm --prefix frontend run test:e2e
```

Ejecutar en entorno seguro; preparar dependencias fijadas antes de medir. Los comandos de capas están en [quickstart 0096](../../quickstart.md); usar harness A corregido, parámetros equivalentes, salida propia. Para nuevas pruebas confirmar módulos reales. Regenerar documentación mediante docs/generar.py ANTES de comprobar.py ci de esta nueva spec. Registrar resultados/omisiones y códigos. No repetir CI histórica 0096. Entregar handoff real validado y esperar auditoría independiente.
