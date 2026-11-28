---
name: revision-semanal
description: Hace el informe de la semana: km frente al plan, sesiones cumplidas, sueño y recuperación, y qué ajustar la semana siguiente. Úsalo cuando el usuario pida la revisión, el resumen o el balance de la semana, o al empezar un lunes.
---

# Revisión semanal

## Cuándo usarlo

- El usuario pide «revisión de la semana», «cómo ha ido la semana», «balance» o similar.
- Un lunes, si el usuario pide ver la semana que acaba de terminar.

## Fuentes de datos

Todo sale de Supabase (`datos_bd.leer_todo()` devuelve actividades y datos diarios) o del dashboard ya generado. No hace falta llamar a Garmin salvo que los datos estén desfasados (ver el skill `actualizar-dashboard`).

| Dato | Dónde |
|---|---|
| Semana del plan (km, tirada larga, sesión clave) | `plan_bd.py ver semanas` |
| Sesiones planificadas por día | Semana tipo de `dayPlan()` en `build_dashboard.py` más las sesiones por fecha (`plan_bd.py ver dias`). Lo más fiable es `dayPlan()` en el navegador, que ya las combina |
| Actividades reales | `datos_bd.leer_todo()["actividades"]` (campos `startTimeLocal`, `distance`, `duration`, `averageHR`, `aerobicTrainingEffect`) |
| Sueño, VFC, Body Battery, FC en reposo | Ya combinados por día en `PL.health` del dashboard (objetos con `sueno_h`, `sueno_pts`, `vfc`, `vfc_estado`, `fc_reposo`, `bb_despertar`…; ver `ARQUITECTURA.md` §4.1); en crudo, `leer_todo()["diario"]` |

El cálculo de la Agenda (`agVerdict`) ya compara plan y realidad día a día: úsalo como referencia para la lógica, pero no lo copies a mano si hay una forma más sencilla de sacar los datos.

## Pasos

1. Fija la semana: lunes a domingo de la semana pedida. Por defecto, la que acaba de terminar.
2. Calcula:
   - Km reales de carrera frente a km del plan de esa semana.
   - Sesiones de calidad y tirada larga: hechas, cambiadas o no hechas.
   - Media de sueño y, si hay datos, VFC y FC en reposo frente a las dos semanas anteriores.
3. Escribe el informe con esta forma:
   - **Balance:** una frase con el veredicto de la semana.
   - **Cumplimiento:** lista corta de sesiones (✓ hecha, ~ cambiada, ✗ no hecha).
   - **Recuperación:** media de sueño y tendencia de VFC o FC en reposo.
   - **Para la semana que viene:** una o dos acciones concretas.
4. Si el usuario quiere cambiar la semana siguiente, deriva al skill `cambiar-plan`. No modifiques el plan desde este skill.

## Reglas de contenido

- Habla en términos de tendencia y decisión. Evita listar cada actividad salvo que el usuario lo pida.
- Si la semana aún no ha terminado, dilo y haz el balance hasta hoy.
- No pegues en el chat cifras de peso ni datos de salud más allá de lo necesario para el balance (sueño y VFC en medias).

## No hacer

- No escribas en Garmin.
- No cambies los datos de Supabase ni los tokens.
