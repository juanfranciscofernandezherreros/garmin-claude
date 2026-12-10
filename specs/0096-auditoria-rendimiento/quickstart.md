# Guía de ejecución prevista — 0096

**Estado**: propuesta; los nuevos comandos no existen todavía. No ejecutar contra dashboard ni BD del usuario.

## Antes de implementar

En copia oficial limpia: git status, git branch --show-current, git log --oneline origin/main.., git config --get core.hooksPath (debe ser .githooks), comprobar los tres hooks y aprobaciones. Si rama distinta de chore/0096-auditoria-rendimiento, detener. Revisar incorporación al flujo Spec Kit local; validar documentos con los comandos correspondientes. El plan fue aprobado el 2026-12-10; no iniciar implementación hasta superar estas comprobaciones locales (T001).

## Herramientas y verificaciones existentes

- Python .venv/Scripts/python.exe, Node 24 y binarios PostgreSQL disponibles. Instalar dependencias fijadas según README, por separado de la medición.
- frontend/tests/performance/benchmark.cjs es el punto de partida histórico; inspeccionar configuración y asegurar aislamiento antes de ejecutar. No usar como medición conectada sin adaptar harness.
- .venv/Scripts/python.exe comprobar.py ci; npm --prefix frontend run api:check, typecheck, lint, format:check, test, build, test:e2e. Verificar fixtures o BD efímera. No ejecutar comprobar.py plan si lee datos reales; registrar exclusión.

## Interfaz propuesta del futuro harness

Desde la raíz, tras aprobación e implementación:

```powershell
.\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil smoke
.\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil base --semilla 96 --salida <ruta-temporal>
.\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil completo --semilla 96 --salida <ruta-temporal>
```

El diseño definitivo documentará opciones, tiempo por bloque medido, guardas, comandos, evidencias y códigos de salida. Perfiles base/completo seleccionables por capa y tamaño; la línea base incluye la matriz completa. Smoke no certifica rendimiento. Antes de publicar evidencias, validar esquema y privacidad; repetir selección equivalente. No publicar perfiles crudos, logs privados ni resultados reales.
