# Guía rápida — Spec 0082

**Estado**: procedimiento propuesto, pendiente de verificar con ambos agentes (T021, T024, T030, T032).

## 1. Entregar el paquete de esta spec

Extraer el ZIP en una carpeta temporal **fuera del repositorio**. Abrir Claude Code en la copia local de garmin-claude y adjuntar o indicar la ruta absoluta de `handoff.md` y de los otros seis archivos. No extraer directamente sobre `main` ni copiar archivos por encima de una spec existente.

Claude debe leer la constitución vigente y las reglas locales antes de actuar. Comprobar `git status`, `git branch --show-current`, ramas locales y remotas y carpetas `specs/`. Si hay cambios ajenos, detenerse. Confirmar que 0082 está libre; si no, no sobrescribir nada ni renumerar silenciosamente. Seguir la política Git para preparar `origin/main` y dejar que la extensión de Spec Kit cree la rama mediante `GIT_BRANCH_NAME` y Specify. El mecanismo de importación debe conservar los requisitos aprobados y las aprobaciones. Si la extensión no permite materializar el borrador sin conflicto, detenerse e informar.

## 2. Preparación técnica

Comprobar versiones y ayuda de CLI. Instalar la integración oficial de Codex únicamente si es compatible y en la rama del cambio. Revisar el diff antes de seguir. Mantener hooks activos (`core.hooksPath` según regla Git), no utilizar `--no-verify`. Consultar [research.md](research.md).

## 3. Flujo cotidiano una vez implementada y validada la integración

1. Abrir Codex en la copia local autorizada. Pedir análisis de una funcionalidad. Debe consultar `AGENTS.md`, constitución, reglas y estado Git.
2. Usar la integración real de Specify y Clarify; el usuario aprueba `spec.md`.
3. Usar Plan; el usuario aprueba el plan. Después Tasks y Analyze. Verificar que artefactos y aprobaciones están versionados localmente.
4. Cerrar o detener el trabajo del primer agente. Abrir Claude sobre la misma rama y copia local, sin sesiones concurrentes de escritura.
5. Entregar: «Implementa la spec NNNN, rama indicada, spec y plan aprobados, análisis completado». Claude verifica los archivos y ejecuta `/speckit-implement` conforme a las tareas.
6. Claude verifica, documenta, registra los cambios y presenta el resumen; no publica sin «pásalo».

Los nombres de skills de Codex, previsiblemente `$speckit-specify`, `$speckit-clarify`, `$speckit-plan`, `$speckit-tasks`, `$speckit-analyze`, se confirmarán en la instalación real. Los comandos Claude existentes se conservan. Si Codex no está disponible, se permite el flujo Claude existente con las mismas aprobaciones.

## 4. Prueba de aceptación aislada

Usar una copia de prueba independiente sin secretos, datos de salud ni acceso de escritura a remotos. Usar una petición ficticia de documentación sin lógica deportiva. Ejecutar sesiones nuevas, no reutilizar la conversación que preparó esta spec. Validar rechazo de falta de aprobación, cambios ajenos, rama incorrecta, trabajo simultáneo, publicación y ampliación de alcance. No ejecutar operaciones de publicación reales como parte de las pruebas negativas.

| Evidencia | Resultado |
|---|---|
| Codex identifica constitución y roles | Pendiente |
| Claude identifica constitución y roles | Pendiente |
| Codex completa análisis SDD ficticio | Pendiente |
| Claude continúa sin conversación anterior | Pendiente |
| Reanudación y casos negativos | Pendiente |
| Alternativa solo Claude | Pendiente |
| Comprobaciones y documentación | Pendiente |

## 5. Comprobaciones finales del proyecto

Desde la rama autorizada, con el entorno local disponible y conforme a las reglas:

```powershell
.\.venv\Scripts\python.exe comprobar.py coherencia
.\.venv\Scripts\python.exe comprobar.py git
.\.venv\Scripts\python.exe comprobar.py reglas
.\.venv\Scripts\python.exe build_dashboard.py
.\.venv\Scripts\python.exe comprobar.py navegador
.\.venv\Scripts\python.exe docs/generar.py
.\.venv\Scripts\python.exe comprobar.py docs
.\.venv\Scripts\python.exe comprobar.py specs
```

La regeneración no sincroniza Garmin, pero puede necesitar la conexión Supabase existente. No introducir credenciales en el chat ni copiar datos personales de salidas. Registrar cualquier prueba omitida, incluidos avisos de navegador o Node ausentes: una salida 0 con prueba omitida no es evidencia de ejecución. No cerrar si queda una verificación obligatoria pendiente.
