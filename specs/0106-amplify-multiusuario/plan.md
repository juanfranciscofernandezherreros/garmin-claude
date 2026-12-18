# Plan de implementación: Acceso público multiusuario en Amplify sin costes fijos

**Carpeta**: `specs/0106-amplify-multiusuario/` | **Fecha**: 2026-12-17 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificación 0106, aprobada por el propietario el 2026-12-17.

**Estado**: aprobado por el propietario el 2026-12-17. Autoriza desarrollar las tareas de la spec con sus puertas, sin autorizar publicación, migración real, despliegue, apertura pública ni gasto.

## Resumen

Mantener la web React/TypeScript, el puente Next.js de Amplify Gen 3, la API REST Python/FastAPI en Lambda privada y la única base PostgreSQL seleccionable local/Amplify. Añadir registro verificado, mapeo inequívoco de identidad, permisos por operación y por fila, contexto de usuario por petición, estados vacíos, configuración de plan propio, ciclo de vida de cuenta y controles preventivos de gasto. La aplicación pública NO se abre hasta acreditar aislamiento, privacidad, migración y capacidad económica con pruebas sintéticas y aprobación de despliegue. El acceso del propietario permanece disponible en el modo anterior hasta completar el cambio; no se mezclará 0105 (Capacitor).

El principal riesgo no es el formulario: la conexión PostgreSQL de Amplify usa `amplify_admin`, que AWS documenta como propietario capaz de eludir RLS en la configuración habitual. Se exige una frontera de datos efectiva, probada con el rol real de ejecución de un entorno sintético. No se cuenta el simple `ENABLE ROW LEVEL SECURITY` como aislamiento acreditado.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Python 3.14 del `.venv` y runtime Lambda actual; Node >=24, Next.js 16.5.1 en `app/`, React 19 y TypeScript 5.9 en `frontend/`. Sin duplicar cálculos.

**Dependencias principales**: FastAPI, Pydantic, pg8000, garminconnect (reservado al propietario), AWS Amplify Gen 3 Better Auth y sus SDK ya instalados, cliente AWS de Lambda, `openapi-fetch`, React Query y Vitest/Playwright. Evitar dependencias nuevas salvo justificación y aprobación del plan revisado.

**Almacenamiento**: PostgreSQL local o Amplify (PostgreSQL 17 gestionado según documentación; confirmar compatibilidad del esquema con la versión local), esquema `garmin`. La API Python sigue siendo la puerta de datos de producto. El puente realiza solo mapeo/autenticación, admisión y ciclo de sesión mediante un módulo acotado de persistencia de identidad; ninguna consulta deportiva directa desde el navegador. Uso de credenciales AWS existentes por SigV4, TLS verificado.

**Pruebas**: backend unitarias, contratos, integraciones sobre `backend/tests/integration/pg_efimero.py` con roles no propietarios, migraciones y reversión en base desechable, dobles de Amplify/Garmin/IA; pruebas Node del puente y MCP; tipos, lint, Vitest, Playwright, axe y navegador. `comprobar.py ci`, `specs`, `topologia`, `contrato`, `coherencia` y controles de cierre. CI de riesgo crítico no puede contar las pruebas de aislamiento como omitidas: habilitar PostgreSQL efímero en el job obligatorio y exigir ejecución real. Pruebas contra el proveedor gestionado solo en entorno sintético aprobado, sin secretos o usuarios reales.

**Plataforma**: Windows 11 para desarrollo local (API `127.0.0.1:5182`, web `127.0.0.1:5180`); Amplify Basic con Next.js y Lambda en AWS ya existentes. El cliente móvil de 0105 usa el mismo servicio HTTPS; ninguna distribución o firma forma parte de 0106.

**Tipo de proyecto**: monorepo, panel conectado, privado por usuario con registro público condicionado.

**Objetivos de rendimiento**: piloto propuesto de hasta 10 cuentas públicas activas, peticiones acotadas y cotas de consumo descritas en [costes.md](costes.md). Medir p95 con 3 usuarios sintéticos en paralelo, conjuntos vacíos y conjuntos de prueba representativos; objetivo p95 de lectura interactiva <= 3 s en caliente, error controlado en frío y ninguna lectura cruzada. El umbral es un objetivo de diseño, no una medición actual. Conservar los benchmarks del propietario y registrar resultados que no alcancen el objetivo.

**Restricciones**: Basic, objetivo coste total 0 €/mes, sin excedentes ni servicios nuevos de pago. No abrir la API local ni la Lambda; no dar permisos sobre datos a `anon`/`authenticated` del API de datos gestionado; no almacenar contraseñas de Garmin de terceros; no registrar contenidos, tokens o direcciones completas. Mantener el MCP personal y las escrituras Garmin autorizadas solo en ámbito del propietario. Registro público cerrado por defecto, sin sincronización ni borrados reales durante pruebas. No se comparte el repositorio.

**Alcance**: ciclo de identidad y cuenta, autorización de las 35 operaciones FastAPI existentes, rutas de sesión del puente, datos y cachés, todas las pestañas de React, contratos y migraciones, protección de costes, pruebas y documentación. Fuera: conexión Garmin de terceros (0106/P1), compilación/distribución móvil (0105), IA y MCP multiusuario, planes de pago.

## Comprobación de la constitución (Constitution Check)

*Puerta antes de fase 0 y tras fase 1; resultado de revisión del diseño, no de pruebas de implementación.*

| Principio (11.0.0, actualizado a 12.0.0 para IX) | Antes de investigación | Después del diseño |
|---|---|---|
| I. La media maratón manda | Cumple: objetivo por usuario, sin suponer el del propietario | Cumple: plan ausente, borrador voluntario, objetivo desde el plan propio y cálculos backend |
| II. Privacidad | Cumple como requisito; riesgo crítico de acceso actual | Cumple en diseño, condicionado a rol/RLS probados, sesión verificada, matriz de las 35 operaciones y preservación de secretos |
| III. Decide el usuario | Cumple: spec aprobada, plan pendiente | Cumple: registro cerrado, 0 €/mes como puerta, ninguna acción Garmin/infra real |
| IV. En español | Cumple | Cumple: UI, contratos y documentación en español |
| V. Un dato en un sitio | Cumple: mantener única base elegida | Cumple: identidad mapeada una vez, plan propio, sin snapshots ni lógica duplicada |
| VI. Una interfaz conectada | Cumple: web React; 0105 aparte | Cumple: web y cliente futuro consumen mismos contratos; no se altera VI ni se reintroduce código retirado |
| VII. Verificado y documentado | Cumple como alcance | Cumple en diseño: CI y auditoría independiente obligatorias, pruebas reales pendientes de implementación |
| VIII. Git | Cumple: rama propia, hooks activos | Cumple: commitear documentos; sin push, PR, merge ni despliegue |
| IX. Colaboración | Cumple: Codex planifica | Cumple: excepción temporal 0106 (constitución 12.0.0): Codex o Claude Code implementan tras plan aprobado y transferencia; un solo escritor; auditor independiente no implementador del candidato |

**Resultado:** diseño admisible, no hay excepción constitucional nueva. Las comprobaciones del entorno gestionado, facturación total, privacidad de terceros, CI, auditoría y autorización de despliegue son puertas no superadas. Si una resulta imposible, se para y se vuelve al diseño; no se justifica un incumplimiento del principio II o III.

## Estructura

### Documentación (de este cambio)

```text
specs/0106-amplify-multiusuario/
├── spec.md                     # aprobada
├── auditoria-inicial.md        # revisión focalizada de base
├── plan.md                     # este documento
├── research.md                 # fase 0: decisiones y alternativas
├── data-model.md               # fase 1: datos, políticas y migración
├── costes.md                   # fase 1: límites y puerta 0 €/mes
├── contracts/
│   ├── api.md                  # contratos de sesión/cuenta y panel vacío
│   └── matriz-operaciones.md   # inventario completo de acceso
├── quickstart.md               # validación y despliegue condicionado
├── checklists/requirements.md  # validación de requisitos
└── tasks.md                    # fase siguiente, tras aprobación del plan
```

### Código (raíz del repositorio, cambios previstos; ninguno realizado en esta fase)

```text
amplify.jsonc                   # login, verificación, cierre de altas por defecto
app/entrar.jsx, app/page.jsx    # entrada, registro y sesión
app/api/v1/[...path]/route.js    # despacho autenticado y lista positiva de operaciones
app/_lib/                       # módulos de sesión, autorización, presupuesto, panel; tests Node
app/mcp/route.js                 # ámbito propietario explícito, admisión común
backend/app/lambda_handler.py   # contexto autenticado por invocación IAM, validación y limpieza
backend/app/main.py, api/        # autorización por petición, estados vacíos y contrato
backend/app/repositories/        # contexto, conexión/tx, identidad, ámbito y claves
backend/app/services/            # caché, panel, plan, exportación/borrado
backend/app/schemas/             # respuesta vacía, perfil, capacidades y errores
backend/db/schema.sql, backend/db/migrations/ # esquema nuevo local y migración aditiva
migrations/                      # nueva migración versionada Amplify; no reescribir inicial
frontend/src/{app,api,data,features,components}/ # sesión, onboarding, pantallas y caché segregada
backend/tests/{unit,integration,contract}/
frontend/tests/                  # aislamiento visual y regresión
infra/template.yaml, infra/README.md # alcance IAM/alias, límites y manual, sin URL pública
.github/workflows/ci.yml, comprobar.py # puerta de seguridad/contrato y cobertura
ARQUITECTURA.md, README.md, CHANGELOG.md, docs/criterios.md, docs/fuente/, specs/README.md # cierre
```

**Decisión de estructura**: conservar el monorepo y la separación existente. Next.js actúa de BFF de identidad, sesión y admisión, FastAPI conserva lógica de producto y repositorios Python; los cambios técnicos de base se aplican mediante migraciones nuevas y versionadas. El acceso directo de la data API de Amplify se mantiene denegado incluso si una persona obtiene el publishable key. No duplicar el backend en TypeScript ni modificar 0105.

## Diseño de ejecución y puertas

| Fase | Entregable previsto | Puerta antes de avanzar |
|---|---|---|
| A — Diagnóstico reproducible | Inventario de rutas, SQL/trigger/cachés, grants, pruebas de rol gestionado y costes; fixtures sin datos reales | Verificar que se puede restringir el rol de ejecución y que el límite económico puede diseñarse. Si no, parar y revisar; sin apertura pública |
| B — Datos e identidad | Migraciones compatibles, mapeo único, permisos, contexto por transacción y cambios de claves; pruebas sintéticas de restauración | RLS real para rol runtime, identidad ausente denegada, integridad y restauración probadas |
| C — Autenticación | Registro cerrado por defecto, verificación, sesiones revocables, límites y perfil | Alta idempotente, revocación y separación de roles probadas; propietario funciona |
| D — API y cachés | Matriz completa, paso de identidad privada, propietario/MCP explícitos, caché segregada y errores | 35 operaciones cubiertas, 0 accesos cruzados y 0 llamadas privilegiadas de usuarios ordinarios |
| E — Panel y cuenta | Onboarding, plan vacío/borrador, permisos UI, exportar, eliminar y privacidad | Todas las secciones sin datos heredados, pruebas móviles web, integridad de borrado y exportación |
| F — Capacidad y cierre | Simulación de presupuestos, prueba de proveedor sintético si autorizada, CI, documentación y auditoría independiente | Todos los SC verificables en OK; coste real de cuenta revisado por propietario y puertas económicas y legales aprobadas |
| G — Integración y apertura | Solo cuando se solicite «pásalo» y luego se autorice la apertura pública; migrar con registro cerrado, comprobar propietario, habilitar piloto y poder cerrar | Auditoría vigente, autorización específica de migración/despliegue/altas, ninguna oferta de pago ni exceso |

La restauración del esquema anterior nunca elimina filas de usuarios públicos ya creados: tras apertura se cierra el registro y se vuelve a un modo compatible que conserva las nuevas filas, o se presenta un procedimiento de recuperación al propietario. No se autoriza restaurar una copia real ni borrar datos como parte de este plan documental.

## Seguimiento de la complejidad

No se solicita ninguna excepción de principios. El rol restringido, el ciclo de cuenta y los límites persistentes aumentan el diseño, pero son necesarios por la ampliación de superficie y de datos de salud. La alternativa de simplemente quitar `id=1` queda descartada por incumplir el principio II. La alternativa de activar Pro o pagar excedentes queda descartada por el principio III.

## Registro del plan

- 2026-12-17 — Setup oficial de Spec Kit ejecutado; fases 0 y 1 documentadas. Plan pendiente de aprobación expresa antes de `$speckit-tasks` e implementación. Validaciones del diseño únicamente; no hay código de producción ni infraestructura modificados.
- 2026-12-17 — El propietario solicita «Vale haz las task» y confirma expresamente «El plan está aprobado también». Aprobación del plan registrada; se autoriza generar tareas y continuar la fase de análisis, sin autorización de publicación ni gasto.

- 2026-12-17 — El propietario aprueba que Codex y Claude Code puedan implementar exclusivamente 0106. Se actualiza la comprobación del principio IX; se mantiene el plan técnico aprobado y las 65 tareas. T001 registra el implementador; T006 adapta y prueba la comprobación de auditoría limitada a esta spec; T063–T065 exigen independencia real respecto de todos los implementadores y hash candidato.
