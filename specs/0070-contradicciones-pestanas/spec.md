# 0070 — Contradicciones entre pestañas (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** corrección
- **Afecta a:** `ui/nutricion.js` (`nutricionVista()`), `coach.py` (predicción de la media), `ui/agenda.js` (texto del día), `ui/forma.js` (`estadoDatos()`); pestañas Nutrición, Resumen, Agenda y Forma (dashboard, APK y app nativa, que leen los mismos datos)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

En la revisión de las 10 pestañas del 30/11 salieron cuatro textos que se contradicen o no se entienden:

1. **Nutrición:** la tarjeta del objetivo dice «hacia finales de enero» y «a ~0,3 kg por semana», pero la tabla de la misma pestaña prevé llegar en febrero (según Garmin) o después de abril (prudente), y la pérdida calculada es otra.
2. **Predicción de la media:** el Resumen da la mejora «frente a hace 3 meses» tomando 84 días, y Forma toma 90. Sale una cifra distinta en cada pestaña.
3. **Agenda:** la tarjeta de ayer termina con «Hoy toca …» aunque la sesión de hoy ya esté hecha.
4. **Forma:** «Sin traducción (código 3)» en la tendencia de forma, un código de Garmin sin significado documentado.

## Objetivo

Que esas cuatro cosas digan lo mismo en todas las pestañas, o no se enseñen si no se pueden explicar.

## Alcance

**Incluye:**
1. **Nutrición:** el objetivo y el ritmo del plan (`textos.objetivo.peso_plazo` y `peso_ritmo`) se enseñan como «Plan: …», y al lado la previsión calculada en la misma pestaña: la fecha en que llegarías según Garmin y la pérdida por semana según Garmin. Así se ve la diferencia en vez de contradecirse.
2. **Predicción:** `coach.py` toma como «hace 3 meses» la predicción de hace 90 días o anterior, igual que Forma (`ago(P, 90)`).
3. **Agenda:** en la tarjeta de ayer, «Hoy toca …» solo sale si hoy aún no hay actividad registrada.
4. **Forma:** la fila «Tendencia de forma» no se enseña mientras su código no tenga traducción (se mantiene el resto de la tarjeta).

**No incluye:**
- Cambiar el objetivo de peso, su plazo ni su ritmo: si el plan dice finales de enero y la previsión dice febrero, decidir qué se cambia es del usuario.
- Los detalles menores de la revisión (gráfica de la pestaña Peso, mejor 10K real o estimado, pulso en reposo de 7 días o de la semana, recuento de carreras con cinta, tirada de 12 km del 28/11, fecha de una nota).
- Compilar ni instalar las apps del móvil.

## Criterios de aceptación

- [x] CA1 — Nutrición enseña el plazo y el ritmo del plan marcados como plan, y junto a ellos la fecha prevista y la pérdida semanal calculadas, que coinciden con la tabla de escenarios.
- [x] CA2 — Resumen y Forma dan la misma mejora de la predicción de la media frente a hace 3 meses.
- [x] CA3 — Con la sesión de hoy hecha, la tarjeta de ayer de la Agenda no dice «Hoy toca»; sin nada hecho hoy, sí.
- [x] CA4 — Forma no enseña «Sin traducción»; el resto del estado de entrenamiento sigue igual.
- [x] CA5 — Si cambia lo que exporta `datos.json`, la app nativa lo pinta igual (`comprobar.py android` en OK).
- [x] CA6 — `build_dashboard.py` en OK y las pestañas afectadas revisadas en escritorio y a 375 px, sin scroll horizontal ni errores de consola.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

1. `nutricionVista()`: subtítulo del objetivo `Plan: ${peso_plazo} · previsión: ${fecha de PG.hit}` (o «después del …» si no se llega), y el de «Faltan» `Plan: ${peso_ritmo} · previsto ~${pérdida semanal Garmin} kg`. Los textos del plan no se tocan.
2. `coach.py`: `timedelta(days=90)` en lugar de 84 para la referencia de la predicción.
3. `agenda.js`: el consejo del día siguiente, cuando ese día es hoy, solo si `A[today]` no tiene actividades.
4. `estadoDatos()`: se quita la fila de la tendencia mientras no haya traducción (comentario con el motivo).
- Si la app nativa pinta alguna de estas tarjetas a mano en Kotlin, se lleva el mismo cambio.

## Riesgos y datos sensibles

- Sin datos de salud en la spec, el changelog ni los commits.
- `comprobar.py coherencia` debe seguir en OK; `peso_plazo` y `peso_ritmo` se siguen exigiendo en el plan.

## Verificación

Regenerar sin sincronizar; revisar Nutrición, Resumen, Forma y Agenda en el navegador en escritorio y a 375 px; `comprobar.py android` y `coherencia`.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario e implementada.
