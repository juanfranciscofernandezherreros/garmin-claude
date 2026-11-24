---
name: cambiar-plan
description: Modifica el plan de entrenamiento del dashboard (sesión de un día, semana completa o carrera) en build_dashboard.py y lo regenera. Úsalo cuando el usuario diga qué hace o qué va a hacer un día, cambie una sesión, añada una carrera o pida ajustar la semana.
---

# Cambiar el plan

## Regla principal

Si el usuario dice qué sesión hace o va a hacer, **el cambio va al dashboard**, no solo al chat. Aconsejarle sin reflejarlo en el plan ya le ha molestado antes.

## Dónde está cada cosa

| Qué cambia | Dónde | Forma |
|---|---|---|
| Un día concreto | `dayPlan()` en `build_dashboard.py` | `M['AAAA-MM-DD'] = {t, label, km, w, st: [[título, texto], ...]}` |
| Una semana (km, tirada, sesión clave) | `PLAN["weeks"]` | `[nº, lunes, fase, km, larga, sesión clave, cuestas, carrera]` |
| Pasos de la sesión de calidad de una semana | `PLAN["detail"]` | `nº: [[paso, texto], ...]` |
| Carreras | `PLAN["races"]` | `["AAAA-MM-DD", nombre, distancia, provisional]` |

Los tipos de día (`t`) y su significado están en la sección 6.3 de [ARQUITECTURA.md](../../../ARQUITECTURA.md).

## Pasos

1. Busca si ya existe una entrada para esa fecha en `dayPlan()`. Si existe, actualízala en lugar de duplicarla.
2. Escribe la entrada con `t`, `label`, `km` y `w` (número de semana). Si la sesión tiene pasos concretos, añade `st`.
3. Si la fecha es hoy o mañana, añade además los consejos del entrenador en `st`: calentamiento, ritmos, FC y una nota de recuperación.
4. Regenera con el skill `actualizar-dashboard` (solo el paso de generación).
5. Comprueba la pestaña **Plan** y la **Agenda** con el skill `verificar-dashboard`.
6. Actualiza `ARQUITECTURA.md` si has cambiado la estructura (no hace falta si solo añadiste una excepción de fecha).

## Ejemplo

El usuario dice: «mañana hago 6 x 800 a 5:10».

```python
M['2026-11-25'] = {t:'q', label:'Series: 6 x 800 m', km:0, w:1, st:[
    ['Calentamiento', '15 min suave + 3 rectas'],
    ['Series', '6 x 800 m a 5:10 /km · 2 min de trote'],
    ['Enfriamiento', '10 min suave'],
    ['Ojo', 'Si las piernas no van bien, quédate en 5 series']]}
```

## Reglas de contenido

- Ritmos siempre en `min:seg /km`, con el mismo formato que el resto del plan.
- No propongas sesiones de pierna intensas si el usuario tiene una carrera o series en los dos días siguientes. Comprueba `dayPlan()` antes.
- Si el día tiene carrera, márcalo como `t:'r'` y pon la distancia en `km`.
- El campo `km` solo cuenta para el total semanal si es un número.

## No hacer

- No cambies `PLAN["races"]` ni una semana completa sin que el usuario lo pida.
- No toques sesiones ya completadas. Si el usuario corrigió algo tras hacerlo, es un dato de la Agenda, no del plan.
- No hagas commit ni push sin pedírselo.
