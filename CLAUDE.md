# garmin-claude

**Excepción aprobada, solo 0096:** consultar la sección «Excepción temporal aprobada: programa 0096» de la constitución y `specs/0096-auditoria-rendimiento/planificacion-futura/DECISIONES-DEFINITIVAS.md`. En esa rama se amplía la spec activa y se ejecuta A–N sin crear nuevas ramas ni pedir otra vez las aprobaciones. Pruebas de aceptación agrupadas al final de todas las implementaciones; no se aplazan hooks, seguridad, diagnósticos previos imprescindibles, validaciones focalizadas necesarias ni auditorías obligatorias. Commits locales y registro de decisiones; corrección autónoma dentro de alcance, objetivos de rendimiento no alcanzados se registran, nuevos defectos fuera de alcance al backlog. No se relajan privacidad, equivalencia, verificación ni puerta de auditoría. No push de implementación ni merge sin permiso específico. Las instrucciones ordinarias de abajo se aplican salvo esta excepción expresa, que caduca al cerrar 0096.


Panel personal de entrenamiento: descarga Garmin Connect, guarda en PostgreSQL (local o Amplify) y genera un dashboard
(una sola web de React conectada a la API local) para preparar la Media Maratón de Madrid del 4 de abril de 2027.

## Stack
- Todo el producto Python está en `backend/` (spec 0091; Python 3.14 del `.venv`, nunca el global): API `/api/v1/`,
  cálculos, servicios, repositorios (`pg8000`, esquema `garmin`, upsert, RLS) y las órdenes en `backend/app/cli/`
  (`garmin_sync.py`, `garmin_details.py`, `garmin_login.py`, `datos.py`, `plan.py`,
  `servidor_local.py`, `dashboard_al_dia.py`). Esquema y migraciones en `backend/db/`.
- Una sola base, en dos modos (`GARMIN_DB_MODO`, spec 0103): `local`, el PostgreSQL local con `GARMIN_DB_URL` y solo
  loopback; o `amplify`, la base de Amplify (`*.db.amplify.app`, TLS verificado, token de `aws amplifygen3 db token`
  al conectar, nunca guardado). Sin base de reserva. Sincronizar y crear entrenamientos del PDF en Garmin, desde el PC o, en producción, desde la
  Lambda con usuario y contraseña de Garmin en variables de producción que pone el propietario (spec 0103, D5 y D7);
  el plan en Garmin, solo desde este PC.
- En la nube (spec 0103, D2): Amplify (Next.js, `app/`) hace el login y sirve la web en `/panel/`; su API pasa cada
  petición a la Lambda privada `garmin-claude-panel` con el mismo `backend/` (`GARMIN_API_MODO=lambda`,
  `app/lambda_handler.py`, token de la base por SigV4). Plantilla y despliegue en `infra/`.
- Modelo público multiusuario (spec 0106, en curso, constitución 11.0.0): implementado en la rama sin desplegar ni migrar (ver `ARQUITECTURA.md` §2.8c): identidad derivada de la sesión, contrato privado v2, RLS con `garmin_runtime`, lista positiva, cuotas con fallo cerrado y cuenta propia. Hasta completar y autorizar esta spec sigue vigente el acceso exclusivo del propietario. Al implementar 0106, el puente deberá derivar la identidad de la sesión, no de parámetros enviados ni del usuario por defecto; no habilites acceso de terceros a secretos o funciones privilegiadas del propietario. Conserva Amplify Basic y verifica coste total 0 €/mes antes de abrir cualquier registro, sin activar ofertas de pago.
- Conector MCP de producción (spec 0104): `https://garmin-claude.amplify.app/mcp` (`app/mcp/route.js`,
  `app/_lib/mcp.mjs`), solo lectura y con el token personal `GARMIN_MCP_TOKEN`, para Claude Code y Codex.
  Pruebas: `node --test app/_lib/`. Configuración en `infra/README.md`.
- `frontend/`: web en React/TypeScript que solo pinta (spec 0093); `montaje.py` compila y deja
  `frontend/dist/` (necesita Node); `ui/*.js` solo es referencia de las pruebas de equivalencia. `comprobar.py topologia` y `contrato` lo vigilan.
- Dashboard local: API en 127.0.0.1:5182 y página en 127.0.0.1:5180.
- No hay más interfaz que la web de React (spec 0095): se retiraron las apps móviles, la del reloj y el HTML sin conexión.
- Plan de entrenamiento en la base, no en el código; el objetivo sale de `textos.objetivo`.
- Proceso con Spec Kit 1.4.6 (desde la 0077) y política de Git en `.claude/rules/git.md` (0078).
- La política de Git se cumple sola (0080): extensión `git` de Spec Kit, bloqueo en `.claude/settings.json`,
  hooks en `.githooks/` (`core.hooksPath`) y `comprobar.py git`. Nunca `--no-verify` sin permiso.
- Dos agentes (0082): Codex analiza y planifica, Claude Code **implementa y verifica**. Contrato común,
  roles y transferencia en `AGENTS.md`; antes de implementar o reanudar, valida el handoff con `comprobar.py transferencia` cuando exista,
  spec `aprobada` o `en curso` con la spec y el plan aprobados en su registro.
  Sin Codex, Claude hace el flujo completo como siempre.
- **Excepción aprobada, solo 0106:** en `feature/0106-amplify-multiusuario` Codex y Claude Code pueden implementar y verificar las tareas aprobadas, alternándose mediante handoff y sin escribir simultáneamente. La auditoría independiente del candidato corresponde a un agente que no haya implementado sus cambios; si ambos han contribuido a la implementación, se requiere un tercer auditor independiente autorizado por el propietario. Ver la excepción temporal 0106 de la constitución. Caduca con el cierre de esa spec; el reparto ordinario y todas las demás garantías se conservan.

## Arrancar y probar
- Abrir: `Abrir dashboard.bat` (API y web). Sincronizar Garmin, aparte: `Actualizar dashboard.bat` (solo `garmin_sync.py` y `garmin_details.py`).
- Web: `cd frontend; npm run build` y `npm run test:e2e`; el backend, `comprobar.py ci`.
- Comprobaciones: `.\.venv\Scripts\python.exe comprobar.py specs` (specs, reglas y docs).
- Verificar en el navegador, en escritorio y a 375 px, sin errores de consola.

## Convenciones
- Todo en español, también resúmenes y cierres; nombres del código tal como están.
- Cada cambio: rama → spec → plan → tareas → commits → «pásalo» (`git.md`, `sdd.md`).
- Nada en Garmin Connect sin confirmación (`--ejecutar`). Ni datos de salud ni `.env` en git.
- Cada cambio se documenta en `ARQUITECTURA.md`, `CHANGELOG.md` y `docs/criterios.md`.
- Reglas por tema en `.claude/rules/`.

Las reglas de producto viven en .specify/memory/constitution.md, el contrato común de los agentes en AGENTS.md
y el estado del producto en specs/README.md
