# Análisis preliminar G — Frontend y gráficas

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Trazabilidad estática

| Pendiente | Requisito | Criterio | Tareas |
|---|---|---|---|
| 0096/P22 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P23 | FR-002 | SC-002 | T006, T007, T008, T009 |
| 0096/P24 | FR-003 | SC-003 | T010, T011, T012, T013 |
| 0096/P25 | FR-004 | SC-004 | T014, T015, T016, T017 |
| 0096/P26 | FR-005 | SC-005 | T018, T019, T020, T021 |
| Transversal | FR-006 | SC-006 | T001 y fases 3–4 |

## Hallazgos a confirmar antes de implementar

| ID | Hallazgo | Acción |
|---|---|---|
| G01 | Aprobaciones y rama definitiva aún no existen. | Crear mediante Spec Kit y registrar las dos aprobaciones antes de tocar producción. |
| G02 | Dependencias: A; coordinar P16/P17 con C/D; dividir si el riesgo aconseja; no bloquear mejoras de Forma independientes. | Revalidar en origin/main actualizado y no asumir tareas de otros bloques realizadas. |
| G03 | Rutas y contratos pueden variar con cambios precedentes. | T001: inventario y revisión de diseño; no inventar archivos ni sobrescribir cambios ajenos. |
| G04 | Objetivos y beneficios son provisionales; la referencia de 0096 tiene limitaciones aceptadas. | Asegurar método reproducible, comparación equivalente y decisiones condicionales con evidencia. |
| G05 | Preferencia de pruebas agrupadas. | Preparar tests primero, ejecutarlos en fase 3; seguridad, hooks y diagnóstico de decisión previos si necesarios. No marcar antes de verificar. |
| G06 | Auditoría depende de commit real. | Handoff validado, revisión independiente y vigencia antes de integración. |

## Resultado preliminar

5 pendientes primarios, 20 unidades heredadas, 28 tareas propuestas en total. Los requisitos y criterios están trazados a las cuatro unidades de cada pendiente y a las verificaciones comunes. Ninguna tarea ejecutada, ningún resultado nuevo de pruebas. Esta revisión no equivale a ejecutar $speckit-analyze ni a auditoría independiente. Confirmar coherencia real después de aprobar spec y generar los artefactos locales. Si se detecta contradicción o dependencia pendiente, resolverla antes de implementar la parte afectada.
