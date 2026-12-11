# Análisis de coherencia SDD — 0096

Fecha: 2026-12-10. Spec y plan aprobados por el propietario el 2026-12-10; tareas pendientes de ejecución. Revisión documental estática equivalente a la fase de análisis, no ejecución del comando local $speckit-analyze, ni auditoría de implementación.

## Trazabilidad

| Requisito | Tareas | Criterios |
|---|---|---|
| FR-001 | T003, T008, T010, T012, T013, T030 | SC-001 |
| FR-002 | T002, T010, T019 | SC-001, SC-003 |
| FR-003 | T011, T012 | SC-001 |
| FR-004 | T004, T015, T018 | SC-002 |
| FR-005 | T014–T018 | SC-002 |
| FR-006 | T020–T024 | SC-003 |
| FR-007 | T006, T007, T025, T026 | SC-004 |
| FR-008 | T027–T029 | SC-005 |
| FR-009 | T003, T008, T009, T012, T018, T022, T024, T026, T029, T030 | SC-001–SC-005 |
| FR-010 | T002, T016, T017, T031 | SC-002, SC-006 |
| FR-011 | T032 | SC-006 |
| FR-012 | T031, T033 | SC-006 |
| FR-013 | T004, T005, T010, T017, T020, T023, T027, T028, T036, T037 | SC-007, SC-008 |
| FR-014 | T005, T009, T033–T042 | SC-007, SC-008 |

## Hallazgos y resolución prevista

| ID | Severidad | Hallazgo | Resolución |
|---|---|---|---|
| A01 | Bloqueante de proceso | Hooks y comandos locales de Spec Kit no ejecutados; el usuario solicitó continuar todas las fases y publicar después de conocer la limitación. | T001: verificar hooks y flujo local. Aprobación del propietario registrada; no implementar hasta superar la comprobación local. |
| A02 | Alta | BaseEfimera configura entorno, pero fallo de aislamiento podría activar fallback a .env; lanzador puede abrir instancia existente. | T004–T005 y T011: identidad, entorno explícito, puertos libres y abortar antes de acceder a datos. |
| A03 | Alta | Benchmark histórico fixture/CPU×4; sync de pruebas elimina sleep. | T019–T024, T027–T029: perfiles separados, pausas representativas y no confundir simulación con tiempo real. |
| A04 | Media | Percentiles altos con cinco o siete muestras no representan colas de latencia. | T003, T008–T009: declarar n, método, suficiencia e incertidumbre. |
| A05 | Media | 60 combinaciones UI por modo y escalas pueden generar ejecución costosa. | Perfiles seleccionables, matriz completa, repetición selectiva, ejecuciones por capa sin comparar condiciones incompatibles. |
| A06 | Alta | Auditoría vale para commit auditado; cierre puede modificar más archivos. | T040–T041: respetar validez de auditoría y coordinar revisión final del commit resultante. |
| A07 | Media | Objetivos de ms son referencias no vinculantes. | T032: presupuestos tras evidencia; ninguna optimización ni bloqueo temporal arbitrario de CI. |

## Resultado

14 FR y 8 SC contemplados por 42 tareas, cinco historias, privacidad, métricas y cierre. No se identifica contradicción de alcance en estos borradores. A01 pendiente. Viabilidad de instrumentación, inventario definitivo, aislamiento de red y ejecución del harness requieren verificación local. Métricas no observables sin cambiar producción deben declararse no medidas; si esenciales, elevar revisión de alcance. No confundir revisión con auditoría independiente ni aprobación del plan.

## Continuación

Aprobación expresa del propietario registrada en spec.md y plan.md el 2026-12-10. Ejecutar las comprobaciones locales de Git y Spec Kit y revalidar el análisis como parte de T001 antes de implementar. Según AGENTS.md, Claude Code implementa y verifica; Codex audita posteriormente en sesión independiente. No se autoriza PR ni merge.


## Revisión de granularidad de tareas — 2026-12-10

A petición del propietario se han ampliado las 42 tareas aprobadas, conservando literalmente sus líneas de checklist, IDs, FR/SC y fases. Cada tarea tiene dependencias, acciones, entregable y verificación/cierre; protocolo común de ejecución/reanudación, puertas de fase, inventarios M1/M2, comandos M3 y checklist M4. La revisión estática automatizada de esta edición comprueba 42 IDs consecutivos, conservación de las líneas originales, 42 fichas con sus cuatro campos y presencia de los 14 FR/8 SC. No se modifican la spec ni el plan aprobados. No se ha ejecutado Spec Kit, Git local, pruebas ni mediciones.

- A01 sigue abierto: T001 es una puerta obligatoria, no se autoriza eludir hooks ni simular ejecución de Spec Kit.
- A02/A03/A04/A05/A07: se precisan precondiciones, métodos y verificación en fichas; no se consideran resueltos en código hasta ejecutar.
- A06: T040–T042 explicitan coordinación del cierre y validez de auditoría; si la regla local exige otro orden o revisión final, elevar discrepancia al propietario, no cerrar/integrar con auditoría inválida.
- Las matrices incluyen operaciones iniciales confirmadas en routers, scripts de package.json y pestañas aprobadas. T002 confirma detalles contra OpenAPI y UI existentes; no se inventan funciones ni se amplía alcance. Los comandos de módulos nuevos son propuestas y se verifican tras crearlos.
- 0/42 tareas ejecutadas; 0/9 mejoras completadas. La siguiente tarea es T001; si una precisión implica un requisito nuevo, volver al propietario antes de realizarla.

## Análisis de coherencia de ampliación — 2026-12-11 (activo)

Se revisó estáticamente el contenido aprobado, la constitución y reglas, los hooks de rama y el validador de specs. No se ha ejecutado speckit-analyze local ni auditoría. La aprobación previa de 14 bloques/224 tareas y las diez decisiones posteriores autorizan consolidar las fases en la spec 0096. Las 112 unidades se preservan exactamente una vez, con trazabilidad por bloque y requisitos/criterios añadidos. Los puntos comunes se consolidan sin repetir pruebas por bloque. T040–T042 históricas siguen pendientes y se ejecutan al cierre global, no antes; T043 es recepción. No se requiere merge de 0096 para iniciar A porque la rama ya contiene el harness. No se modifican hooks, validador ni workflow. Los resultados históricos no son pruebas del producto ampliado.

| Bloque | Origen | Requisito | Criterio | Tareas |
|---|---|---|---|---|
| A | 0096/P10, 0096/P27, 0096/P28 | FR-015 | SC-009 | T044–T057 |
| B | 0096/P12, 0096/P13, 0096/P14 | FR-016 | SC-010 | T058–T071 |
| C | 0096/P15, 0096/P16, 0096/P19 | FR-017 | SC-011 | T072–T085 |
| D | 0096/P17, 0096/P18 | FR-018 | SC-012 | T086–T095 |
| E | 0096/P20 | FR-019 | SC-013 | T096–T101 |
| F | 0096/P21 | FR-020 | SC-014 | T102–T107 |
| G | 0096/P22, 0096/P23, 0096/P24, 0096/P25, 0096/P26 | FR-021 | SC-015 | T108–T129 |
| H | 0096/P11 | FR-022 | SC-016 | T130–T135 |
| I | 0096/P3 | FR-023 | SC-017 | T136–T141 |
| J | 0096/P4, 0096/P7 | FR-024 | SC-018 | T142–T151 |
| K | 0096/P5 | FR-025 | SC-019 | T152–T157 |
| L | 0096/P6 | FR-026 | SC-020 | T158–T163 |
| M | 0096/P8 | FR-027 | SC-021 | T164–T169 |
| N | 0096/P1, 0096/P2, 0096/P9 | FR-028 | SC-022 | T170–T183 |
| Transversal | Global | FR-029 | SC-023 | T043, T184–T191, T040–T042 |

### Resolución de contradicciones

- Constitución 6.0.0 y reglas explícitas: excepción limitada a 0096; la regla de rama por cambio se mantiene fuera de este programa. No crear nuevas ramas ni esperar integración.
- FR-013 histórico no bloquea cambios productivos aprobados a partir de T043. P1–P28 pasan al alcance de ampliación sin duplicar backlog ni borrar histórico.
- Pruebas al final de A–N, guardas, diagnósticos previos y validaciones focalizadas imprescindibles siguen activos. Criterios obligatorios no cumplidos no se dan por superados; objetivos de rendimiento no alcanzados se registran y se continúa. Condicionales requieren decisión demostrada.
- Autonomía técnica dentro del alcance, dependencias compatibles seguras y cambios API/esquema recuperables aprobados; no autorización para datos reales, cambios destructivos, publicación de implementación, modificación administrativa remota ni merge.
- Riesgo crítico: auditoría independiente final obligatoria, conservar cualquier intermedia obligatoria. No falsificar transferencia, resultados, estado o vigencia de auditoría. T040–T042 se coordinan con revisión final del delta documental. Auditoría histórica permanece bloqueada hasta revisión real.
- P7/0085/P1: configurar check obligatorio en GitHub es acción administrativa distinta, preparar y verificar cuando haya autorización; no afirmar completado si no se puede acreditar. No detiene trabajo independiente; puede impedir cierre completo si es requisito obligatorio no verificado.

### Resultado

29 FR y 23 SC, 112 unidades de origen, 14 preparaciones y 14 puntos de control, T043 de recepción, 8 pasos globales y T040–T042 de cierre, además de T001–T039 verificadas. 149 tareas nuevas T043–T191; todas pendientes. Los diseños auxiliares de los paquetes son referencias aprobadas que deben confirmarse contra código actual durante T043 y las preparaciones. Esta revisión es documental; la ejecución, comprobaciones locales y la auditoría siguen pendientes. No se requieren nuevas decisiones rutinarias del propietario antes de iniciar T043.
