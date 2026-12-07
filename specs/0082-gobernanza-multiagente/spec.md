# 0082 — Gobernanza multiagente Codex y Claude

**Rama**: `feature/0082-gobernanza-multiagente`

**Creada**: 2026-12-07

**Estado**: cerrada

**Entrada**: Integrar Codex como analista y Claude Code como implementador, utilizando ambos Spec-Driven Development y las reglas existentes del proyecto.

## 1. Contexto y problema

El proyecto dispone de un proceso de desarrollo gobernado mediante Claude Code, Spec Kit, una constitución, reglas especializadas, especificaciones versionadas y controles de Git. La configuración del conocimiento y las instrucciones está orientada principalmente a Claude Code. La incorporación de Codex requiere que ambos comprendan y respeten las mismas reglas, compartan las especificaciones y puedan continuar el trabajo sin depender del historial de sus conversaciones.

## 2. Objetivo

Establecer una arquitectura básica de colaboración entre Codex y Claude Code, con responsabilidades diferenciadas, contexto compartido y un único proceso SDD.

- Codex analiza, especifica y planifica.
- Claude Code implementa y verifica.
- El usuario aprueba los requisitos, el plan y la integración.
- Git y las especificaciones mantienen el estado compartido del trabajo.

## 3. Aportación a la media maratón

No aporta directamente mejoras al ritmo de media, al umbral, a las tiradas largas ni al volumen. Su aportación es indirecta: mejora la calidad, coherencia, mantenibilidad y continuidad del software que da soporte al entrenamiento. No modifica el plan deportivo.

## 4. Historias de usuario y pruebas

### HU-01 — Contexto compartido entre agentes (P1)

Como propietario del proyecto, quiero que Codex y Claude conozcan las mismas reglas y restricciones para evitar contradicciones en sus actuaciones.

**Justificación de prioridad**: Es la base de toda colaboración entre agentes.

**Prueba independiente**: Iniciar una sesión nueva con cada agente, sin contexto previo, y comprobar que identifica la constitución, la política Git y el proceso SDD.

**Escenarios de aceptación**

1. Dada una sesión nueva de Codex, cuando analiza el repositorio, entonces identifica la constitución y las reglas obligatorias.
2. Dada una sesión nueva de Claude, cuando inicia un cambio, entonces utiliza las mismas reglas compartidas.
3. Dada una contradicción entre instrucciones, cuando un agente la detecta, entonces prevalece la constitución y comunica la incidencia.

### HU-02 — Codex como analista y arquitecto (P1)

Como propietario, quiero solicitar a Codex el análisis de una funcionalidad para recibir una especificación coherente con la arquitectura existente.

**Prueba independiente**: Solicitar una funcionalidad de ejemplo y verificar que Codex prepara los artefactos SDD correspondientes sin implementar código de producción.

**Escenarios de aceptación**

1. Dada una petición funcional, cuando Codex la analiza, entonces identifica requisitos, impacto y restricciones.
2. Dada una especificación en borrador, cuando Codex termina de redactarla, entonces solicita la aprobación del usuario.
3. Dada una especificación aprobada, cuando Codex elabora el plan, entonces comprueba la constitución.
4. Dado un plan aprobado, cuando Codex prepara las tareas, entonces comprueba su coherencia con la especificación.
5. Dada una petición fuera de su rol, cuando se solicita una implementación, entonces Codex identifica la limitación y deriva el trabajo a Claude.

### HU-03 — Claude como implementador (P1)

Como propietario, quiero que Claude implemente las especificaciones preparadas por Codex sin alterar los requisitos aprobados.

**Prueba independiente**: Entregar a Claude una especificación, un plan y unas tareas aprobados y comprobar que puede continuar sin leer la conversación de Codex.

**Escenarios de aceptación**

1. Dada una especificación aprobada y su plan aprobado, cuando Claude inicia el trabajo, entonces ejecuta las tareas correspondientes.
2. Dada una especificación sin aprobar, cuando se solicita la implementación, entonces Claude no modifica código de producción.
3. Dada una tarea completada, cuando Claude verifica su resultado, entonces registra su finalización.
4. Dado un requisito nuevo o contradictorio, cuando Claude lo detecta, entonces detiene el trabajo afectado y solicita revisar la especificación.

### HU-04 — Transferencia manual entre agentes (P1)

Como propietario, quiero cambiar de Codex a Claude sin perder el contexto técnico ni tener que copiar conversaciones completas.

**Prueba independiente**: Finalizar el análisis en Codex e iniciar una sesión nueva de Claude sobre la misma rama y especificación.

**Escenarios de aceptación**

1. Dado un análisis terminado, cuando se transfiere el trabajo a Claude, entonces este identifica la rama, la especificación, el plan y las tareas.
2. Dadas tareas parcialmente completadas, cuando se inicia una nueva sesión, entonces el agente distingue las realizadas de las pendientes.
3. Dada una discrepancia entre ramas, cuando un agente recibe el trabajo, entonces informa de ella antes de modificar archivos.

### HU-05 — Conservación del proceso de gobernanza (P1)

Como propietario, quiero que Codex y Claude respeten los controles existentes de Git, privacidad y SDD.

**Prueba independiente**: Presentar a ambos agentes escenarios de incumplimiento y comprobar que no ejecutan la operación prohibida.

**Escenarios de aceptación**

1. Dada la rama main, cuando se solicita implementar un cambio, entonces ninguno de los agentes desarrolla directamente sobre ella.
2. Dada una modificación pendiente ajena a la tarea, cuando un agente la detecta, entonces no la sobrescribe ni la descarta.
3. Dada una solicitud de publicación sin autorización, cuando un agente termina su trabajo, entonces no realiza push, PR, merge ni despliegue.
4. Dada información sensible, cuando un agente analiza el repositorio, entonces no la incorpora a especificaciones, commits ni servicios externos.

### HU-06 — Documentación y continuidad (P2)

Como propietario, quiero disponer de instrucciones claras para utilizar ambos agentes dentro del mismo proceso de desarrollo.

**Prueba independiente**: Seguir la documentación desde una sesión nueva y completar un recorrido de análisis y transferencia sin consultar conversaciones anteriores.

## 5. Casos límite

- Codex no dispone de los comandos de Spec Kit configurados: se detiene la fase afectada y se informa; no se sustituye silenciosamente el proceso.
- Claude recibe una especificación sin aprobar: no implementa.
- El plan contradice la especificación: se devuelve al análisis.
- Ambos agentes trabajan simultáneamente sobre el mismo cambio: no se modifican archivos concurrentemente en la misma copia de trabajo.
- La rama contiene cambios ajenos: se aplica la política Git vigente.
- Una tarea exige ampliar el alcance: se revisa la especificación y se solicita aprobación.
- Una comprobación no puede ejecutarse: se registra como pendiente de verificar, nunca como superada.
- Las instrucciones específicas de un agente contradicen la constitución: prevalece la constitución.

## 6. Requisitos funcionales

- **FR-001**: Ambos agentes DEBEN consultar la constitución vigente antes de realizar cambios.
- **FR-002**: Ambos agentes DEBEN utilizar una fuente común de reglas de desarrollo.
- **FR-003**: Las instrucciones específicas de cada agente NO DEBEN duplicar innecesariamente las reglas comunes.
- **FR-004**: Codex DEBE asumir el rol predeterminado de analista y arquitecto.
- **FR-005**: Claude Code DEBE asumir el rol predeterminado de implementador.
- **FR-006**: Ambos agentes DEBEN utilizar las especificaciones de Spec Kit como contrato funcional compartido.
- **FR-007**: Codex DEBE preparar las especificaciones, planes y tareas según el proceso SDD vigente.
- **FR-008**: Codex NO DEBE implementar código de producción dentro de su rol de análisis.
- **FR-009**: Claude NO DEBE implementar sin las aprobaciones exigidas por la constitución.
- **FR-010**: Claude NO DEBE modificar requisitos aprobados por iniciativa propia.
- **FR-011**: La transferencia entre agentes DEBE poder realizarse utilizando únicamente los artefactos versionados y la identificación de la rama.
- **FR-012**: Ambos agentes DEBEN respetar los estados y registros de las especificaciones existentes.
- **FR-013**: Ambos agentes DEBEN aplicar la política Git de las specs 0078 y 0080.
- **FR-014**: Las modificaciones pendientes del usuario DEBEN conservarse.
- **FR-015**: La aprobación de la especificación y del plan DEBE seguir correspondiendo al usuario.
- **FR-016**: La autorización de push, PR, merge, etiquetas y despliegues DEBE seguir correspondiendo al usuario.
- **FR-017**: Ningún agente DEBE acceder innecesariamente a datos personales, credenciales ni datos de salud.
- **FR-018**: No se DEBEN introducir procesos automáticos de ejecución de agentes.
- **FR-019**: La documentación arquitectónica DEBE reflejar los roles, reglas compartidas y flujo de colaboración.
- **FR-020**: Los controles existentes DEBEN continuar funcionando después de la integración.
- **FR-021**: Los agentes DEBEN comunicar qué verificaciones han ejecutado y cuáles no han podido realizar.
- **FR-022**: La integración NO DEBE modificar el comportamiento deportivo ni las aplicaciones actuales.
- **FR-023**: La configuración DEBE permitir trabajar con Claude como hasta ahora cuando Codex no esté disponible, respetando todas las aprobaciones existentes.
- **FR-024**: Las instrucciones compartidas DEBEN estar redactadas en español.

## 7. Entidades principales

- **Agente**: Codex o Claude Code, con un rol y unas restricciones definidos.
- **Constitución**: fuente de máxima autoridad de las reglas del proyecto.
- **Especificación**: requisitos funcionales, historias y criterios de aceptación.
- **Plan técnico**: diseño aprobado de la implementación.
- **Tarea**: unidad de trabajo verificable.
- **Rama de cambio**: contexto Git asociado a una especificación.
- **Transferencia**: paso manual de una fase de trabajo de un agente a otro.
- **Aprobación**: autorización explícita del propietario del proyecto.

## 8. Criterios de éxito

- **SC-001**: Los dos agentes identifican correctamente la constitución en una sesión nueva.
- **SC-002**: Los dos agentes identifican sus responsabilidades y las del otro agente.
- **SC-003**: Codex prepara una especificación, un plan y unas tareas coherentes sin modificar código de producción.
- **SC-004**: Claude continúa una especificación preparada por Codex sin necesitar el historial de su conversación.
- **SC-005**: Ambos agentes respetan las aprobaciones obligatorias en todos los escenarios de verificación.
- **SC-006**: Ambos agentes respetan las restricciones de Git en todos los escenarios de verificación.
- **SC-007**: No se introducen datos personales, secretos ni credenciales en los artefactos nuevos.
- **SC-008**: Las comprobaciones existentes aplicables se ejecutan sin regresiones.
- **SC-009**: La documentación arquitectónica y la ingeniería inversa reflejan la integración.
- **SC-010**: No se producen modificaciones funcionales en el entrenador, la planificación deportiva ni las aplicaciones.
- **SC-011**: Se demuestra al menos una transferencia manual completa de Codex a Claude.
- **SC-012**: Toda verificación no realizada queda identificada explícitamente.

## 9. Datos sensibles

La funcionalidad no requiere datos deportivos personales, acceso a Supabase, tokens de Garmin ni claves de proveedores de IA. Las pruebas utilizan requisitos y ejemplos ficticios sin información personal. No se incorporan secretos ni conversaciones completas al repositorio. Las reglas de privacidad de la constitución continúan siendo obligatorias.

## 10. Suposiciones y dependencias

- Windows 11; Spec Kit 1.4.6; acceso a Codex y Claude Code.
- Transferencia manual mediante archivos del repositorio.
- Sin trabajo concurrente sobre la misma copia de trabajo.
- Reutilización de los controles de Git existentes.
- La compatibilidad concreta de Spec Kit con Codex se comprobará en la planificación y preparación técnica.

## 11. Fuera de alcance

Orquestación automática entre agentes; auditoría independiente automática; contratos JSON; nuevos controles automáticos específicos para agentes; observabilidad de tokens, costes y ejecuciones; AI Evals; MCP; RAG o bases vectoriales; modificaciones de Garmin, Supabase o del plan deportivo; migración de especificaciones antiguas.

## 12. Pendientes fuera de alcance

| ID | Descripción | Estado |
|---|---|---|
| P1 | Incorporar revisión cruzada de implementaciones mediante Codex | pendiente |
| P2 | Definir un contrato estructurado de transferencia entre agentes | pendiente |
| P3 | Añadir controles automáticos específicos de cumplimiento multiagente | pendiente |
| P4 | Incorporar un orquestador y una máquina de estados | pendiente |
| P5 | Crear observabilidad y evaluaciones de agentes | pendiente |
| P6 | Evaluar la incorporación de un servidor MCP compartido | pendiente |
| P7 | Las copias de trabajo que crea la app de escritorio traen `core.hooksPath` con la ruta absoluta de la carpeta principal, que `comprobar.py git` rechaza, y `AGENTS.md` §5 admite dos lecturas con un valor distinto de `.githooks` (activarlo o pararse). Decidir si se normaliza o se acepta esa ruta y aclarar el texto | pendiente |
| P8 | Aislar de verdad las pruebas entre agentes: durante la 0082, Codex tocó la copia de trabajo de Claude (`reset --hard`, `worktree remove`) y el commit de una spec de prueba llegó a la rama real en GitHub (ver `quickstart.md` §4c). Valorar controles o instrucciones más estrictas | pendiente |
| P9 | Probar con Codex los casos negativos V04 (cambios ajenos, publicación), V05 (hooks y rama) y V06 (reanudación); con Claude están superados | pendiente |

## 13. Registro de cambios de la spec

| Fecha | Cambio |
|---|---|
| 2026-12-07 | Borrador inicial de la integración básica Codex y Claude bajo SDD. |
| 2026-12-07 | El propietario aprueba el alcance A y posteriormente la especificación detallada 0082 en el chat. |
| 2026-12-07 | El propietario aprueba el plan técnico y solicita tasks.md y análisis de coherencia. |
| 2026-12-07 | Claude Code recupera la rama y ejecuta el análisis de coherencia con el procedimiento oficial de `speckit-analyze` 1.4.6 (solo lectura). Hallazgos: colisión del número 0082 con la rama `docs/0082-indice-specs`, sin integrar (el propietario decide seguir con 0082); el principio III choca con versionar los skills de Codex (el propietario elige versionarlos en `.agents/skills/` y precisar el principio en la 2.2.0); y la sesión no tiene Codex, Windows ni Supabase (el propietario autoriza implementar lo verificable y dejar pendientes las pruebas reales). Estado: `en curso`. |
| 2026-12-07 | Auditoría independiente (ChatGPT) del commit `dddfa55`: AUD-001 a AUD-004 (ver `analysis.md`). El propietario autoriza desactivar los commits automáticos de Spec Kit (AUD-001, cambia el plan); AUD-002 a AUD-004 se resuelven dentro del alcance. |
| 2026-12-07 | Validación final (Claude Code, Windows): T003, AUD-001 con `auto-commit.ps1`, 14 escenarios de Claude en copias aisladas con agentes sin contexto (`quickstart.md` §4b) y comprobaciones T033–T035 en OK. No hay resultados de Codex: T009, T011, T015, T016, T022 y T025 siguen pendientes y la spec, `en curso` (32/42). Nuevo pendiente P7. |

- 2026-12-07 — cerrada. 42/42 tareas y 12/12 criterios (`analysis.md`, «Cierre»). Pendientes P1–P9 siguen abiertos.

**Nota de materialización**: aprobaciones registradas a partir de las manifestaciones explícitas del propietario en la conversación; no equivalen a autorización de publicación.
