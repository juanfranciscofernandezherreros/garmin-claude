---
name: crear-entrenamiento-garmin
description: Crea y envía al reloj un entrenamiento nuevo en Garmin Connect (series, tirada o sesión con ritmos por paso). Úsalo cuando el usuario pida crear, programar o enviar un entrenamiento al reloj. Escribe en la cuenta de Garmin, así que exige confirmación antes de crear nada.
---

# Crear un entrenamiento en Garmin

## Regla principal

Esta tarea **escribe en la cuenta de Garmin del usuario**. Nunca ejecutes el script de creación sin antes mostrarle el entrenamiento completo y recibir un sí explícito. Un error aquí deja un entrenamiento duplicado o con ritmos equivocados en su reloj.

## Plantillas que ya existen

Las plantillas están en `scripts/entrenamientos/`, versionadas en git. Lee primero su [README](../../../scripts/entrenamientos/README.md): explica qué patrón enseña cada una y las piezas comunes (ritmo objetivo, pasos, subir, programar y enviar).

| Script | Sirve para |
|---|---|
| `scripts/entrenamientos/arnes.py` y `huellas.json` | Prueba sin Garmin: `comprobar.py entrenamientos` ejecuta cada script con un Garmin falso y compara la huella de lo que enviaría. |
| `scripts/entrenamientos/garmin_comun.py` | Módulo común: protección, login, ritmos y subir/programar/enviar. Todos los scripts lo usan. |
| `scripts/entrenamientos/create_workout_10x400.py` | Series cortas repetidas, con grupo de repetición. El más sencillo. |
| `scripts/entrenamientos/create_workout_300_800.py` | Series combinadas con ritmo objetivo distinto en cada distancia. |
| `scripts/entrenamientos/create_club_november.py` | Varias sesiones creadas en una sola ejecución. |
| `scripts/entrenamientos/create_club_5x1000_progresivo.py` | Series con ritmo que baja serie a serie, cada paso con su rango. |
| `scripts/entrenamientos/create_zara_race.py` | Plan de carrera km a km con `ExecutableStep`. |

Todos salen sin tocar Garmin salvo que se ejecuten con `--ejecutar`. Sus fechas son pasadas y los IDs que borran están marcados como `OBSOLETO`: no los reutilices.

## Pasos

1. **Reúne los datos:** fecha, tipo de sesión, bloques (calentamiento, series, recuperación, enfriamiento), distancias o tiempos, y ritmos objetivo en `min:seg /km`.
2. **Comprueba el plan:** mira `dayPlan()` para esa fecha. Si ya hay una sesión planificada, dile al usuario cuál es y pregunta si reemplazarla.
3. **Muestra el entrenamiento** en una lista con cada paso, su distancia o tiempo y su ritmo. Pregunta: «¿Lo creo y lo envío al reloj?».
4. **Espera la confirmación.** Un «sí» a la lista exacta vale. Si pide cambios, vuelve al paso 3.
5. **Crea el entrenamiento** con un script nuevo en `scripts/entrenamientos/`, copiado de la plantilla más parecida. Usa el módulo común `garmin_comun.py` (`proteger`, `conectar`, `ritmo`/`rango`, `subir`) en vez de copiar el login o la protección, y deja `proteger(__doc__, __file__)` antes de `conectar()`. Quita los IDs `ANTERIOR` salvo que sustituyas un entrenamiento real. Ejecútalo primero sin opciones (debe salir con «no se ha tocado Garmin»). Después, `comprobar.py entrenamientos` lo ejecuta con un Garmin falso y la red bloqueada: si va bien, guarda su huella con `comprobar.py entrenamientos actualizar` (spec 0020). Solo entonces, con la confirmación del usuario, `.venv\Scripts\python.exe scripts\entrenamientos\<script>.py --ejecutar`.
6. **Comprueba el resultado:** el script debe devolver el id del entrenamiento creado. Confirma al usuario el id y el nombre.
7. **Actualiza el plan** con el skill `cambiar-plan`, para que el dashboard muestre la misma sesión.

## Reglas de contenido

- Ritmos en `min:seg /km`, con tolerancia de ±5 s como máximo, salvo que el usuario pida otra cosa.
- Si hay una carrera en los dos días siguientes, no propongas series de alta intensidad sin avisar.
- El nombre del entrenamiento debe dejar claro qué es (por ejemplo, «Club 5x1000 progresivo»).

## No hacer

- No borres entrenamientos de Garmin (`delete_workout`) sin confirmación explícita y el id exacto.
- No ejecutes con `--ejecutar` ninguna de las plantillas existentes: sus fechas y sus IDs son de entrenamientos pasados.
- No subas a git un script nuevo sin preguntar. Si se sube, queda en `scripts/entrenamientos/` como una referencia más y se añade a su README.
