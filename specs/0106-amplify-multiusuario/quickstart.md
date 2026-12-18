# Guía de validación futura — 0106

Esta guía describe cómo validar después de implementar y aprobar el plan; no se ha ejecutado la implementación ni ninguna migración real. Usar solo datos inventados y dobles. No leer `.env`, `.garmin_tokens`, `data/`, secretos, producción ni Garmin para estas pruebas.

## 1. Preparación y puertas

En la copia de desarrollo autorizada, comprobar rama `feature/0106-amplify-multiusuario`, árbol limpio, spec `aprobada` con registro de aprobación de plan, hooks y handoff al implementador.

```powershell
git status --short --branch
git config --get core.hooksPath
git log --oneline origin/main..HEAD
```

Usar Python del entorno `.venv\Scripts\python.exe`, Node >=24 y dependencias fijadas. No iniciar el dashboard real ni ejecutar `Actualizar dashboard.bat`. Preparar clúster PostgreSQL de pruebas mediante `backend/tests/integration/pg_efimero.py`; exigir disponibilidad de binarios `initdb`, `pg_ctl`, `psql`; adaptar fixture para rol restringido y contexto con 3 cuentas, sin hacer conexión a base real. La CI ubuntu existente usa Python instalado por el workflow; adaptar el job para que las pruebas críticas no se omitan.

## 2. Pruebas existentes y nuevas

Comandos de validación de la implementación (la ubicación concreta de nuevos módulos se reflejará en las tareas):

```powershell
$raiz = (Get-Location).Path
$python = Join-Path $raiz '.venv\Scripts\python.exe'
$env:PYTHONPATH = "$raiz;$raiz\backend"
Push-Location backend
& $python -m unittest discover -s tests -t .
Pop-Location
node --test app/_lib/
.\.venv\Scripts\python.exe comprobar.py git
.\.venv\Scripts\python.exe comprobar.py specs
.\.venv\Scripts\python.exe comprobar.py ci
```

El descubrimiento de tests sigue la configuración oficial de `backend/README.md` y `_ci_backend()` de `comprobar.py`. Antes de ejecutar, confirmar que los tests y fixtures no apuntan a servicios reales. No considerar `skipped` los tests críticos como aprobados. Node usa dobles de auth, SQL/Lambda, secretos falsos y trazas de invocaciones; ningún test contacta cuenta real.

En `frontend/`:

```powershell
npm ci --no-fund
npm run api:check
npm run typecheck
npm run lint
npm run format:check
npm run test
npm run build
npm run test:e2e
```

E2E con servidor de fixtures, tres sesiones ficticias, navegación de teclado, tema claro/oscuro, escritorio y 375 px y consola limpia. Confirmar que no hay tracking o datos de terceros en localStorage, sessionStorage o caches persistentes.

## 3. Escenarios de aceptación ejecutables

| Escenario | Pasos con dobles/fixtures | Resultado |
|---|---|---|
| SC-001 Alta y revocación | Registro A y B, verificación, login, reset, logout; reutilizar cookie invalidada, registrar dos veces | Solo identidad verificada/admitida entra; no duplica perfiles; revoca credenciales antiguas, respuesta genérica |
| SC-002 Panel nuevo | Entrar como cuenta nueva sin plan ni datos; visitar doce pestañas y crear borrador vacío | Cero actividades, listas vacías, métricas ausentes, sin plan del propietario, sin errores ni falsa nutrición/ritmos |
| SC-003 Matriz de rutas | Ejecutar las 35 antiguas y todas las nuevas con P/A/B/anónimo/revocado; IDs y fechas coincidentes; consultar API de datos directamente con rol público | No acceso ni cambios cruzados; operaciones permitidas correctas; 0 invocaciones externas en denegaciones; roles públicos sin acceso directo |
| SC-004 Reutilización y concurrencia | Alternar usuarios en misma Lambda caliente, error a medio commit, cookies y ETags cruzados, respuestas de red tardías; consulta sin predicado con rol runtime | RLS demuestra aislamiento aun sin filtro; limpieza de contexto y pool; cachés y respuestas no se mezclan |
| SC-005 Migración | Cargar base sintética equivalente a previa, comparar recuentos/huellas/relaciones, aplicar migración nueva, generar mismo ID externo para A/B, ensayar rollback antes y después del alta | Sin pérdida ni reasignación de propietario, colisiones válidas; después del alta no se aplica rollback destructivo |
| SC-006 Secretos y efectos | Solicitar Garmin, PDF/IA y MCP con usuario común o evento sin identidad; repetir como P con dobles | Denegaciones antes de servicios; dueño conserva D5/D6/D7; MCP limitado a P, no escribe; respetar rutas solo PC |
| SC-007 Consumo | Simular 10 altas, carrera por undécimo cupo, contador agotado/indisponible y alias timeout, error posterior a reserva, envío fuera del BFF | Reservas atomizadas, sin llamada facturable cuando falta capacidad, sin auto-upgrade; registro seguro apagado ante incertidumbre |
| SC-008 Datos propios | Reautenticar, exportar A paginada, intentar cursor de B, solicitar borrado A e interrumpir antes/después del proveedor; simular restauración | Exportación solo A; reanudación sin reapertura ni credenciales activas; datos B/P intactos y no resucitar identidad eliminada |
| SC-009 Accesibilidad | Registro, login, perfil, panel vacío y cuentas en web a 375 px, ambos temas | Sin scroll horizontal ni errores, formularios con etiquetas, teclado, foco y feedback comprensible |
| SC-010 Cierre | CI obligatoria, matriz de cobertura, pruebas de rol real gestionado sintético si autorizadas, revisión de costes/privacidad y auditoría | Ningún bloqueo o prueba crítica omitida; evidencia para cada criterio; apertura solo tras decisión explícita |

## 4. Prueba específica de Amplify (pendiente y condicionada)

El clúster efímero prueba PostgreSQL, no las restricciones del relé gestionado. Con autorización posterior y sin activar servicios de pago, probar un backend local y/o preview desechable aprobado, usando datos y cuentas sintéticas; verificar el rol concedido por el relé, `SET LOCAL ROLE` o `FORCE RLS` efectivo, políticas/conexiones y grants de data API. Probar autenticación de correo con el mecanismo local; en servicio desplegado las direcciones reservadas pueden no recibir email. Comprobar cierre de altas real, login del usuario de prueba verificado, revocación y plazo efectivo. No pedir ni mostrar credenciales, no ejecutar `db token` contra producción ni desplegar preview sin permiso. Si la frontera de acceso, revocación o coste no es viable, informar y bloquear la apertura; prueba pendiente, no superada.

## 5. Integración y activación (manual por autorización separada)

1. Implementador deja commits verificados, documentación, handoff; auditor independiente revisa commit candidato y emite audit válido. Plan de reversión comprobado.
2. Solicitar «pásalo» del propietario para publicación e integración. CI obligatoria en OK; no mezclar con 0105 sin análisis de conflictos.
3. Antes de cualquier migración real: autorización específica, copia/estrategia de restauración aprobada y verificación de que no hay escritores de versión antigua. Registro público cerrado, facturación/protección y aviso aprobados. No consultar, copiar ni mostrar datos sensibles durante la verificación por agente.
4. Despliegue inicial con registro deshabilitado. Operador verifica propietario y, si autoriza, piloto sintético/real limitado y métricas. Capacidades, cuotas y fail-closed confirmados. Solo después, autorización explícita de habilitar registro.
5. Ante anomalía: cerrar altas y nuevas llamadas públicas, conservar datos, comprobar propietario y aplicar rollback compatible; no subir de plan, borrar cuentas ni restaurar datos reales sin decisión. Los derechos de usuarios en pausa se gestionan por procedimiento aprobado. Si el servicio gratuito pausa, explicar temporalmente indisponibilidad y reanudar manualmente según las condiciones del proveedor.

## Estado de las pruebas

Todos los pasos de verificación de código, CI, relé gestionado, facturación, auditoría independiente, migración y despliegue están pendientes. En fase de plan solo se verifica estructura de documentos, cobertura de las operaciones y coherencia de los diseños con la Constitución.

## T003 · Escenarios sintéticos

Desde la raíz, ejecutar `node --test app/_lib/multiusuario.test.mjs` y, con backend en PYTHONPATH y el entorno virtual del proyecto, `python -m unittest backend.tests.integration.test_entradas_multiusuario`. Cada llamada a escenario() y cuentas_multiusuario() carga una copia nueva. Los dobles de integración fallan si se invocan y no salen a la red.
