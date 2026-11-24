---
name: crear-entrenamiento-garmin
description: Crea y envía al reloj un entrenamiento nuevo en Garmin Connect (series, tirada o sesión con ritmos por paso). Úsalo cuando el usuario pida crear, programar o enviar un entrenamiento al reloj. Escribe en la cuenta de Garmin, así que exige confirmación antes de crear nada.
---

# Crear un entrenamiento en Garmin

## Regla principal

Esta tarea **escribe en la cuenta de Garmin del usuario**. Nunca ejecutes el script de creación sin antes mostrarle el entrenamiento completo y recibir un sí explícito. Un error aquí deja un entrenamiento duplicado o con ritmos equivocados en su reloj.

## Plantillas que ya existen

Usa como base uno de estos scripts, que ya funcionan con la biblioteca `garminconnect`:

| Script | Sirve para |
|---|---|
| `create_workout_300_800.py` | Series por distancia con ritmo objetivo y recuperación trotando. |
| `create_workout_10x400.py` | Series cortas repetidas, con grupo de repetición. |
| `create_club_5x1000_progresivo.py` | Series con ritmo que baja serie a serie, cada paso con su rango. |
| `create_zara_race.py` | Plan de carrera km a km con `ExecutableStep`. |

No están en git (el `.gitignore` los excluye), así que búscalos en el disco local antes de decir que no existen.

## Pasos

1. **Reúne los datos:** fecha, tipo de sesión, bloques (calentamiento, series, recuperación, enfriamiento), distancias o tiempos, y ritmos objetivo en `min:seg /km`.
2. **Comprueba el plan:** mira `dayPlan()` para esa fecha. Si ya hay una sesión planificada, dile al usuario cuál es y pregunta si reemplazarla.
3. **Muestra el entrenamiento** en una lista con cada paso, su distancia o tiempo y su ritmo. Pregunta: «¿Lo creo y lo envío al reloj?».
4. **Espera la confirmación.** Un «sí» a la lista exacta vale. Si pide cambios, vuelve al paso 3.
5. **Crea el entrenamiento** con un script nuevo en la raíz del proyecto, basado en la plantilla. Ejecútalo con `.venv\Scripts\python.exe`.
6. **Comprueba el resultado:** el script debe devolver el id del entrenamiento creado. Confirma al usuario el id y el nombre.
7. **Actualiza el plan** con el skill `cambiar-plan`, para que el dashboard muestre la misma sesión.

## Reglas de contenido

- Ritmos en `min:seg /km`, con tolerancia de ±5 s como máximo, salvo que el usuario pida otra cosa.
- Si hay una carrera en los dos días siguientes, no propongas series de alta intensidad sin avisar.
- El nombre del entrenamiento debe dejar claro qué es (por ejemplo, «Club 5x1000 progresivo»).

## No hacer

- No borres entrenamientos de Garmin (`delete_workout`) sin confirmación explícita y el id exacto.
- No dejes scripts de creación sin revisar en el repositorio: cópialos a `scripts/` solo si el usuario lo pide, y no los subas a git sin preguntar.
- No guardes el id del entrenamiento en ningún fichero versionado.
