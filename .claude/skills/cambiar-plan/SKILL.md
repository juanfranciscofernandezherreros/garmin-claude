---
name: cambiar-plan
description: Modifica el plan de entrenamiento del dashboard (sesión de un día, semana completa o carrera) en plan.json y lo regenera. Úsalo cuando el usuario diga qué hace o qué va a hacer un día, cambie una sesión, añada una carrera o pida ajustar la semana.
---

# Cambiar el plan

## Regla principal

Si el usuario dice qué sesión hace o va a hacer, **el cambio va al dashboard**, no solo al chat. Aconsejarle sin reflejarlo en el plan ya le ha molestado antes.

## Dónde está cada cosa

Todos los datos del plan están en `plan.json` (raíz del proyecto). No hay que tocar código.

| Qué cambia | Sección de `plan.json` | Forma |
|---|---|---|
| Un día concreto | `dias` | `"AAAA-MM-DD": {"t": …, "label": …, "km": …, "w": …, "st": [[título, texto], …]}` |
| Una semana (km, tirada, sesión clave) | `semanas` | `{"n": 3, "lunes": "AAAA-MM-DD", "fase": …, "km": …, "larga": …, "clave": …, "cuestas": …, "carrera": …}` |
| Pasos de la sesión de calidad de una semana | `detalle` | `"nº": [[paso, texto], …]` |
| Carreras | `carreras` | `{"fecha": "AAAA-MM-DD", "nombre": …, "distancia": "10K", "provisional": 0}` |
| Estrategia de una carrera | `textos.carreras` | `"nombre": [[título, texto], …]` (el nombre debe aparecer en el de la carrera) |
| Ejercicios de gimnasio o de fuerza en casa | `textos.gimnasio` (`A`, `B`, `L`) o `textos.fuerza_casa` | `[[ejercicio, series], …]` |
| Ritmos de referencia de la pestaña Plan | `textos.ritmos` y `textos.ritmos_nota` | `[["Rodaje fácil", "6:45–7:15 /km"], …]` |
| Bloques «Cuestas y bajadas» de la pestaña Plan (objetivos, carga, semana tipo…) | `textos.claves` | `[[título, texto], …]` |
| Texto de rodaje, tirada larga, gimnasio o funcional (con huecos como `{km}` o `{rutina}`) | `textos.sesiones` (`e_rodaje`, `l_tirada`, `gym_intro`, `hx_full`…) y `textos.frases` | Cambia el texto, no el nombre del hueco |
| Texto fijo de un tipo de sesión (Pilates, cycling, activación, descanso…) | `textos.sesiones` | `"nombre": [[título, texto], …]`. No cambies los nombres de las claves |

La semana tipo (qué toca cada día de la semana según su número) es lógica y está en `dayPlan()` de `build_dashboard.py`. Solo se toca con una spec.

Los tipos de día (`t`) y su significado están en la sección 6.3 de [ARQUITECTURA.md](../../../ARQUITECTURA.md). El formato completo está en la regla `plan.md`.

## Pasos

1. Busca si ya existe esa fecha en `dias`. Si existe, actualízala en lugar de duplicarla.
2. Escribe la entrada con `t`, `label`, `km` y `w` (número de semana). Si la sesión tiene pasos concretos, añade `st`. Si quieres dejar un comentario interno, usa `nota`: no se muestra.
3. Si la fecha es hoy o mañana, añade además los consejos del entrenador en `st`: calentamiento, ritmos, FC y una nota de recuperación.
4. Regenera con el skill `actualizar-dashboard` (solo el paso de generación). Antes de generar se valida el formato de `plan.json` (spec 0010): fechas, tipo de día, `km` numérico, semana existente, pasos `[título, texto]`. Si hay un error, la generación se para y dice la sección, la entrada y el motivo (por ejemplo `dias.2026-11-31: fecha no válida o imposible`). Un campo desconocido solo da aviso. Para comprobarlo sin generar: `.\.venv\Scripts\python.exe comprobar.py plan`.
5. Comprueba la pestaña **Plan** y la **Agenda** con el skill `verificar-dashboard`.
6. Registra el cambio en `CHANGELOG.md` como «sin spec» (es un cambio de plan dictado en el chat).

## Ejemplo

El usuario dice: «mañana hago 6 x 800 a 5:10».

```json
"2026-11-25": {"t": "q", "label": "Series: 6 x 800 m", "km": 0, "w": 1, "st": [
  ["Calentamiento", "15 min suave + 3 rectas"],
  ["Series", "6 x 800 m a 5:10 /km · 2 min de trote"],
  ["Enfriamiento", "10 min suave"],
  ["Ojo", "Si las piernas no van bien, quédate en 5 series"]]}
```

## Reglas de contenido

- JSON estricto: comillas dobles, sin comas finales, sin comentarios.
- Ritmos siempre en `min:seg /km`, con el mismo formato que el resto del plan.
- No propongas sesiones de pierna intensas si el usuario tiene una carrera o series en los dos días siguientes. Comprueba el calendario antes.
- Si el día tiene carrera, márcalo como `"t": "r"` y pon la distancia en `km`.
- El campo `km` solo cuenta para el total semanal si es un número.

## No hacer

- No cambies `carreras` ni una semana completa sin que el usuario lo pida.
- No toques sesiones ya completadas. Si el usuario corrigió algo tras hacerlo, es un dato de la Agenda, no del plan.
- No hagas commit ni push sin pedírselo.
