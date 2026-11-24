---
paths:
  - "build_dashboard.py"
---

# Reglas para el plan de entrenamiento

El plan vive en `build_dashboard.py`: `PLAN["races"]`, `PLAN["weeks"]`, `PLAN["detail"]` y la función `dayPlan()`.

## Cuando el usuario cuente una sesión

Si dice qué sesión hace un día (p. ej. «hoy toca Strong + Spinning»), **no basta con aconsejarle en el chat**: hay que reflejarlo en el dashboard.

1. Cambio puntual: `M['AAAA-MM-DD'] = {t, label, km, w, st: [[título, texto], ...]}` dentro de `dayPlan()`.
2. Cambio de semana: `PL.weeks` y `PL.detail`, en la misma función o en las constantes de plan.
3. Regenera con el skill `actualizar-dashboard` (solo generación).
4. Añade en `st` los consejos del entrenador para esa sesión.

## Formato

- Fechas siempre `YYYY-MM-DD`.
- Ritmos en `min:seg /km`, con el mismo formato que el resto del plan.
- Si el día tiene carrera, `t:'r'` y la distancia en `km`.
- El campo `km` solo cuenta para el total semanal si es un número.

## Índices posicionales

- Si cambias la forma de un array de `PL` (por ejemplo `PL.weeks`), actualiza la tabla de índices de `ARQUITECTURA.md` §4.1 **y** todas las lecturas en el código.
- Busca las lecturas con `Grep` antes de dar el cambio por hecho.

## Fechas fijas

- Las excepciones de `dayPlan()` tienen fechas fijas. Revísalas al cambiar de semana.
- No toques sesiones ya completadas. Si el usuario corrigió algo después, eso es un dato de la Agenda, no del plan.

## Funciones duplicadas

- No declares dos veces la misma función o constante en el `<script>` del HTML. Ya pasó con `fH` y rompió todo el dashboard.
