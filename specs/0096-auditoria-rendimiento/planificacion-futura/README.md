# Preparación de los 14 bloques del backlog 0096

**FLUJO ACTIVO:** el propietario ha autorizado el programa A–N en la misma rama 0096. Leer [DECISIONES-DEFINITIVAS.md](DECISIONES-DEFINITIVAS.md) y [ARRANQUE.md](ARRANQUE.md). Ya no se materializan 14 ramas/specs futuras; los cuatro artefactos y auxiliares de cada paquete son referencias aprobadas integradas en [spec](../spec.md), [plan](../plan.md), [tareas activas](../tasks.md) y [análisis](../analysis.md). Los estados y pasos anteriores se conservan como histórico y quedan sustituidos donde contradigan la ampliación. Una batería de aceptación global y handoff final, salvo obligatorias intermedias. No esperar merge de 0096; no tocar main.

**Estado:** contenido de los 14 paquetes aprobado expresamente por el propietario el 2026-12-11; pendiente de materialización y validación SDD por cambio. No son aún specs registradas. **Fecha:** 2026-12-11.

El registro único de pendientes es [spec.md](../spec.md#pendientes-fuera-de-alcance); el [plan maestro](../plan-ejecucion-backlog.md) conserva las 112 unidades de trabajo. Aquí se desglosan en 14 paquetes con cuatro artefactos candidatos, 224 tareas propuestas (112 heredadas + 112 comunes de preparación, verificación y entrega). P1/P2 se asignan a N para verificación global, no para duplicar código. P4/P7 se consolidan en J; P8 en M. No hay números de specs reservados. Un bloque puede subdividirse tras revisar el riesgo.

| Bloque | Spec candidata | Origen | Unidades | Tareas | Artefactos |
|---|---|---|---:|---:|---|
| A | [Infraestructura de medición fiable](A-medicion-fiable/spec.borrador.md) | 0096/P10, 0096/P27, 0096/P28 | 12 | 20 | [Plan](A-medicion-fiable/plan.borrador.md) · [Tareas](A-medicion-fiable/tasks.borrador.md) · [Análisis](A-medicion-fiable/analysis.borrador.md) |
| B | [Conexiones PostgreSQL y caché](B-conexiones-cache/spec.borrador.md) | 0096/P12, 0096/P13, 0096/P14 | 12 | 20 | [Plan](B-conexiones-cache/plan.borrador.md) · [Tareas](B-conexiones-cache/tasks.borrador.md) · [Análisis](B-conexiones-cache/analysis.borrador.md) |
| C | [Lectura eficiente del histórico y JSON](C-lectura-historico/spec.borrador.md) | 0096/P15, 0096/P16, 0096/P19 | 12 | 20 | [Plan](C-lectura-historico/plan.borrador.md) · [Tareas](C-lectura-historico/tasks.borrador.md) · [Análisis](C-lectura-historico/analysis.borrador.md) |
| D | [API por pestañas y redundancias](D-api-por-pestanas/spec.borrador.md) | 0096/P17, 0096/P18 | 8 | 16 | [Plan](D-api-por-pestanas/plan.borrador.md) · [Tareas](D-api-por-pestanas/tasks.borrador.md) · [Análisis](D-api-por-pestanas/analysis.borrador.md) |
| E | [Cálculos incrementales](E-calculos-incrementales/spec.borrador.md) | 0096/P20 | 4 | 12 | [Plan](E-calculos-incrementales/plan.borrador.md) · [Tareas](E-calculos-incrementales/tasks.borrador.md) · [Análisis](E-calculos-incrementales/analysis.borrador.md) |
| F | [Arranque ultrarrápido](F-arranque/spec.borrador.md) | 0096/P21 | 4 | 12 | [Plan](F-arranque/plan.borrador.md) · [Tareas](F-arranque/tasks.borrador.md) · [Análisis](F-arranque/analysis.borrador.md) |
| G | [Frontend y gráficas](G-frontend/spec.borrador.md) | 0096/P22, 0096/P23, 0096/P24, 0096/P25, 0096/P26 | 20 | 28 | [Plan](G-frontend/plan.borrador.md) · [Tareas](G-frontend/tasks.borrador.md) · [Análisis](G-frontend/analysis.borrador.md) |
| H | [Sincronización fiable](H-sincronizacion-fiable/spec.borrador.md) | 0096/P11 | 4 | 12 | [Plan](H-sincronizacion-fiable/plan.borrador.md) · [Tareas](H-sincronizacion-fiable/tasks.borrador.md) · [Análisis](H-sincronizacion-fiable/analysis.borrador.md) |
| I | [Calidad, modularidad y tipado](I-calidad/spec.borrador.md) | 0096/P3 | 4 | 12 | [Plan](I-calidad/plan.borrador.md) · [Tareas](I-calidad/tasks.borrador.md) · [Análisis](I-calidad/analysis.borrador.md) |
| J | [Eficacia de pruebas y CI](J-pruebas-ci/spec.borrador.md) | 0096/P4, 0096/P7 | 8 | 16 | [Plan](J-pruebas-ci/plan.borrador.md) · [Tareas](J-pruebas-ci/tasks.borrador.md) · [Análisis](J-pruebas-ci/analysis.borrador.md) |
| K | [Seguridad y privacidad](K-seguridad/spec.borrador.md) | 0096/P5 | 4 | 12 | [Plan](K-seguridad/plan.borrador.md) · [Tareas](K-seguridad/tasks.borrador.md) · [Análisis](K-seguridad/analysis.borrador.md) |
| L | [Backups, restauración y migraciones](L-resiliencia/spec.borrador.md) | 0096/P6 | 4 | 12 | [Plan](L-resiliencia/plan.borrador.md) · [Tareas](L-resiliencia/tasks.borrador.md) · [Análisis](L-resiliencia/analysis.borrador.md) |
| M | [Diseño y accesibilidad](M-diseno-accesibilidad/spec.borrador.md) | 0096/P8 | 4 | 12 | [Plan](M-diseno-accesibilidad/plan.borrador.md) · [Tareas](M-diseno-accesibilidad/tasks.borrador.md) · [Análisis](M-diseno-accesibilidad/analysis.borrador.md) |
| N | [Simplificación y auditoría final de madurez](N-auditoria-final/spec.borrador.md) | 0096/P1, 0096/P2, 0096/P9 | 12 | 20 | [Plan](N-auditoria-final/plan.borrador.md) · [Tareas](N-auditoria-final/tasks.borrador.md) · [Análisis](N-auditoria-final/analysis.borrador.md) |

## Aprobación expresa y restricciones

El [registro de aprobaciones](APROBACIONES.md) fija las ocho decisiones y el contenido de cada spec/plan/tareas aprobado. **No se autoriza el merge de 0096.** A depende de la integración de 0096 en main; mientras no esté autorizada, completar T040–T042 sin integrar y no implementar A sobre una base incorrecta. Los nombres de borrador se conservan como material de origen; las aprobaciones se trasladan a las specs reales al materializar. No solicitar nuevamente aprobación del mismo contenido.

## Recepción y siguiente paso

1. Leer las reglas y el handoff de 0096. El propietario acepta el fallo histórico de CI: no repetir esa batería. La planificación puede continuar mientras se tramita el cierre real; no falsear el veredicto ni integrar una rama bloqueada.
2. Para cada bloque, Codex materializa spec con Spec Kit desde origin/main actualizado, rama y número reales, tras comprobar hooks. Revisar si dependencias están integradas y registrar la aprobación expresa de la spec del manifest. Solo después materializar plan/tareas/analysis y registrar aprobación expresa del plan ya concedida al contenido. Consultar de nuevo únicamente ante cambios sustantivos o decisiones que no cubra la aprobación. Los borradores evitan reconstruir la planificación, no sustituyen el flujo local ni las aprobaciones. Si 0096 sigue sin integrarse, usar los borradores para revisión/planificación sin implementar sobre una rama ajena.
3. Claude implementa las tareas aprobadas consecutivamente, escribe tests durante la implementación, agrupa pruebas finales por spec, no aplaza seguridad/hooks ni diagnóstico imprescindible. Marca solo tras verificar, registra estados en spec de origen, entrega handoff real validado con receptor Codex y SHA exacto. No se crean handoffs ficticios.
4. Codex audita cada cambio cuando las reglas lo exijan; el propietario prefiere auditoría global al final cuando sea posible. Publicación e integración solo con autorización específica por cambio. Continuar con el siguiente bloque. P1–P28 permanecen pendientes hasta evidencia real.

## Comprobaciones de esta publicación

Revisión estática: 14 paquetes × 4 documentos, P1–P28 asignados exactamente una vez, 112 unidades de origen, 224 tareas propuestas; referencias FR/SC y tareas por bloque. No se ha ejecutado Spec Kit local, hooks, CI ni pruebas. No se afirma que todas las rutas o decisiones estén vigentes después de futuras implementaciones.

## Auxiliares y arranque

Leer primero [ARRANQUE.md](ARRANQUE.md): prerrequisitos reales de Spec Kit, CI remota y transferencia. Cada carpeta tiene research.borrador.md, data-model.borrador.md, quickstart.borrador.md y checklists/requisitos.borrador.md, además de cuatro artefactos originales. C/D/H incluyen diseño de contratos candidato; A incluye recepción técnica con rutas verificadas estáticamente. Los auxiliares son propuestas, no aprobaciones ni resultados ejecutados.
