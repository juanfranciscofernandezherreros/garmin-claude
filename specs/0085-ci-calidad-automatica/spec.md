# Especificación: Integración continua y calidad automática

**Carpeta**: `specs/0085-ci-calidad-automatica/`

**Creada**: 2026-12-07

**Estado**: cerrada

**Petición**: implantar una validación CI reproducible para comprobar automáticamente la calidad antes de integrar cambios en `main`.

## Aportación a la media maratón

No modifica directamente ritmo, umbral, tiradas ni volumen. Aporta indirectamente calidad y continuidad al software que da soporte al entrenamiento.

## Escenarios de uso y pruebas

### Historia 1 - Validación automática de Pull Requests (Prioridad: P1)

Como propietario del repositorio, quiero que cada Pull Request contra `main` ejecute automáticamente las comprobaciones aplicables y muestre sus resultados.

**Por qué esta prioridad**: evita integrar cambios sin pruebas reproducibles.

**Prueba independiente**: abrir una PR ficticia válida y comprobar que el workflow termina con todos los checks obligatorios en OK.

**Escenarios de aceptación**:

1. **Dado** un Pull Request contra `main`, **cuando** se crea o actualiza, **entonces** se ejecuta el workflow CI.
2. **Dado** un workflow en ejecución, **cuando** aparece una ejecución más reciente de la misma PR, **entonces** la anterior se cancela.
3. **Dado** un workflow válido, **cuando** termina, **entonces** publica un resumen con pruebas superadas, fallidas y omitidas.

### Historia 2 - Validación local unificada (Prioridad: P1)

Como agente o desarrollador, quiero ejecutar localmente la misma matriz de comprobaciones que ejecuta CI mediante `comprobar.py ci`.

**Por qué esta prioridad**: reduce diferencias entre Codex, Claude y GitHub Actions.

**Prueba independiente**: ejecutar `comprobar.py ci` localmente y comparar sus pruebas con las declaradas en el workflow.

**Escenarios de aceptación**:

1. **Dado** un repositorio limpio, **cuando** se ejecuta `comprobar.py ci`, **entonces** se ejecutan las comprobaciones independientes del entorno.
2. **Dado** un fallo intencionado, **cuando** se ejecuta la matriz, **entonces** el comando termina con error.
3. **Dado** una prueba obligatoria no ejecutable, **cuando** se ejecuta la matriz, **entonces** queda como omitida y el resultado global falla.

### Historia 3 - Seguridad y reproducibilidad (Prioridad: P1)

Como propietario, quiero que CI funcione sin credenciales ni datos reales y tenga permisos mínimos.

**Por qué esta prioridad**: el repositorio maneja datos de entrenamiento y credenciales locales que nunca deben entrar en CI.

**Prueba independiente**: revisar el workflow, ejecutar en un entorno limpio y comprobar que no accede a Garmin, Supabase, `.env`, `.garmin_tokens` ni `data/`.

**Escenarios de aceptación**:

1. **Dado** un runner limpio, **cuando** se ejecuta CI, **entonces** usa solo dependencias y datos ficticios versionados.
2. **Dado** el workflow, **cuando** se inspeccionan sus permisos, **entonces** solo tiene lectura de contenido salvo justificación aprobada.

### Historia 4 - Check preparado para proteger `main` (Prioridad: P2)

Como propietario, quiero un check estable que pueda seleccionarse posteriormente en el ruleset de `main`, sin modificar todavía ese ruleset.

**Por qué esta prioridad**: separa la verificación técnica de la decisión de activar la protección.

**Prueba independiente**: comprobar que el check aparece en GitHub y que sus estados distinguen éxito, fallo y omisión obligatoria.

**Escenarios de aceptación**:

1. **Dado** un fallo obligatorio, **cuando** termina CI, **entonces** el check estable falla.
2. **Dado** que todas las comprobaciones obligatorias pasan, **cuando** termina CI, **entonces** el check queda superado y no integra por sí solo.

### Casos límite

- Runner Linux sin Edge/Chrome o sin toolchain Android/Connect IQ.
- Comprobación que necesita Windows, Supabase, Garmin o datos locales.
- Checkout detached de GitHub Actions frente a una rama local.
- Dependencia Python o Node no disponible en la versión esperada.
- Prueba que modifica accidentalmente un repositorio o rama real.
- Reejecución concurrente de la misma Pull Request.

## Requisitos

### Requisitos funcionales

- **FR-001**: Debe existir un workflow en `.github/workflows/` activado en `pull_request` contra `main` y en `workflow_dispatch`.
- **FR-002**: El workflow DEBE usar un entorno limpio con versiones controladas de Python y Node.
- **FR-003**: Debe existir `comprobar.py ci` como entrada local unificada de la matriz CI.
- **FR-004**: La validación DEBE distinguir pruebas superadas, fallidas y omitidas.
- **FR-005**: Una prueba obligatoria fallida u omitida DEBE producir un resultado global fallido.
- **FR-006**: El workflow DEBE publicar un resumen consultable mediante `$GITHUB_STEP_SUMMARY`.
- **FR-007**: El workflow DEBE cancelar ejecuciones obsoletas de la misma Pull Request.
- **FR-008**: Las pruebas DEBEN reutilizar la lógica existente y no duplicar comprobaciones.
- **FR-009**: Las pruebas Git DEBEN usar repositorios temporales aislados y no modificar ramas, etiquetas ni repositorios reales.
- **FR-010**: CI NO DEBE acceder a Garmin, Supabase de producción, `.env`, `.garmin_tokens`, `data/` ni datos personales.
- **FR-011**: El workflow DEBE declarar permisos mínimos de solo lectura salvo justificación explícita.
- **FR-012**: Debe existir un nombre estable de check preparado para un ruleset futuro, sin modificar todavía el ruleset de `main`.
- **FR-013**: La publicación de rama/PR y la autorización de merge DEBEN seguir siendo decisiones separadas del propietario.
- **FR-014**: La integración NO DEBE modificar la lógica deportiva, el dashboard funcional ni las aplicaciones actuales.

## Criterios de éxito

### Resultados medibles

- **SC-001**: Una PR válida ejecuta automáticamente todas las pruebas obligatorias declaradas.
- **SC-002**: Una prueba intencionadamente fallida produce un check fallido.
- **SC-003**: Una prueba obligatoria omitida produce un check fallido y no se cuenta como superada.
- **SC-004**: La validación local y la remota reutilizan la misma matriz y lógica.
- **SC-005**: Las pruebas de transferencia no modifican el repositorio original ni `main`.
- **SC-006**: CI funciona sin credenciales ni datos reales.
- **SC-007**: Los resultados son consultables en el resumen de GitHub.
- **SC-008**: Las comprobaciones existentes aplicables continúan en OK.
- **SC-009**: El check estable queda disponible para seleccionarse posteriormente en la protección de `main`.
- **SC-010**: El workflow es compatible con Spec Kit, Codex y Claude Code.

## Supuestos

- El runner principal será Ubuntu; las pruebas específicas de Windows se identificarán como opcionales u omitidas justificadamente.
- Python y Node se fijarán en versiones compatibles con el proyecto.
- No se instalarán toolchains de Android, Connect IQ o Garmin salvo que una comprobación independiente lo requiera y sea reproducible.
- No se modificará el ruleset de `main` en esta spec.

## Datos sensibles

- No se usarán datos personales, deportivos reales, credenciales, tokens, Garmin Connect ni Supabase de producción.
- Los escenarios de Git y transferencia usarán repositorios temporales y datos ficticios.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Activar el check en el ruleset de protección de `main` | Decisión posterior del propietario | alta | pendiente |
| P2 | Despliegues automáticos | Restricción de alcance | baja | pendiente |
| P3 | Observabilidad de costes de CI | Restricción de alcance | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-07 — creada como borrador tras revisar `main`, las specs 0082 y 0084 y la protección actual del repositorio.
- 2026-12-07 — el propietario aprueba crear la rama y la spec, y acepta `comprobar.py ci` como comando local unificado.
- 2026-12-07 — el propietario aprueba la spec y autoriza preparar el plan.
- 2026-12-07 — el propietario aprueba el plan y autoriza generar las tareas.
- 2026-12-07 — el propietario aprueba las tareas y autoriza implementar.
- 2026-12-07 — Claude Code recibe el handoff de Codex (2cd7ea3, transferencia en OK) y pasa a `en curso`. En la implementación, dos decisiones nuevas dentro del plan, registradas en `research.md`: D007 (se instala la biblioteca `garminconnect`, con `pydantic`, sin red ni cuenta, porque `entrenamientos` la necesita para ser obligatoria) y D008 (`coherencia` con un plan ficticio versionado, `ci/plan_ficticio.json`, en vez de omitirla). T001–T006, T011 y T012 verificadas en local, también con una simulación de GitHub Actions (clon sin `.env` ni datos, HEAD suelto, entorno de Python vacío): `comprobar.py ci` en OK con 12/12 obligatorias.
- 2026-12-07 — Con autorización del propietario, rama subida y PR #59 en borrador (verde, 12/12) y PR de prueba #60 (error de sintaxis y omisión obligatoria en rojo, cancelación de una ejecución en marcha, verde al restaurar), cerrada sin mezclar y con la rama borrada. T007–T010 y T013–T017 verificadas; ruleset de `main` sin cambios. El resumen de GitHub se comprueba en local y de forma indirecta en GitHub (sin sesión en el navegador).
- 2026-12-07 — cerrada.
