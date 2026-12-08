# Revisión de pestañas

Se aplica siempre (spec 0071). Cuando el usuario diga **«revisa todas las pestañas»** (o algo equivalente: «mira qué no cuadra», «abre todas las pestañas»), se hace **siempre igual**.

## Dónde

- El dashboard abierto en `http://127.0.0.1:5180` (la API está en 5182), con los datos de ese momento. Si no está abierto, se abre con `Abrir dashboard.bat`.
- **No se sincroniza** con Garmin, salvo que el usuario lo pida.

## Qué

Abrir y leer las 10 pestañas: **Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso**. Leer los textos, no solo mirar que tengan contenido.

## Cruces fijos

| Dato | Dónde se compara |
|---|---|
| Km de la semana, hechos y previstos | Hoy, Resumen, Agenda y Plan |
| Sesión clave, tirada larga y próxima carrera | Hoy, Resumen, Agenda y Plan |
| Objetivo de la media y ritmos | Plan, Artículos y Resumen |
| Peso, meta y previsión | Resumen, Nutrición y Peso |
| Predicción de carrera y VO2 máx. | Resumen y Forma |
| Textos de los días («Hoy toca», «Mañana toca») | Agenda y Hoy |
| Textos sin traducir o en inglés | Todas |
| Lo que cuentan las Notas | Frente a las actividades de esos días |

Si aparece algo que no está en la tabla, también se dice.

## Resultado

1. Lo que cuadra, en pocas líneas.
2. Contradicciones **importantes**: dos pestañas dan distinto el mismo dato, o un texto confunde o es falso.
3. Contradicciones **menores**: etiquetas, periodos distintos (7 días frente a la semana), recuentos.
4. Aparte, lo que es **decisión del plan** y no un fallo (por ejemplo, ritmos más prudentes que la predicción de Garmin).

Con cada punto, la pestaña y lo que dice, para que el usuario lo pueda ver.

## Límites

- La revisión **no cambia nada**. Los arreglos se proponen y llevan spec (regla `sdd.md`).
- Las **Notas** son del usuario: se comentan, no se tocan.
- Los datos de salud se enseñan solo en el chat; no van a git, specs ni registros (regla `privacidad.md`).
- Si se repite una contradicción que se podría detectar sola, proponer añadirla a `comprobar.py coherencia` (regla `coherencia.md`).
