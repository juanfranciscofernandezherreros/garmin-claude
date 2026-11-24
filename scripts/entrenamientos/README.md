# Scripts de entrenamientos (referencia)

Ejemplos reales de cómo crear un entrenamiento en Garmin Connect con la biblioteca `garminconnect`, programarlo en una fecha y enviarlo al reloj. Se usan como **plantilla** para crear sesiones nuevas.

> **No se ejecutan tal cual.** Cada script sale sin tocar Garmin salvo que se lance con `--ejecutar`. Las fechas son pasadas y los IDs que borran (`ANTERIOR`, `ANTERIORES`…) son de entrenamientos ya eliminados: están marcados como `OBSOLETO`.

## Qué enseña cada script

| Script | Patrón | Úsalo para |
|---|---|---|
| [create_workout_10x400.py](create_workout_10x400.py) | Calentamiento + grupo de repetición (`create_repeat_group`) + enfriamiento, sin ritmo objetivo. | Series cortas repetidas (10x400, 8x200…). El más sencillo. |
| [create_workout_300_800.py](create_workout_300_800.py) | Grupo con dos distancias distintas y ritmo objetivo por paso (`pace.zone`). Borra antes una versión anterior. | Series combinadas con ritmos diferentes (300+800, 400+200…). |
| [create_club_november.py](create_club_november.py) | Función `subir()` que crea, programa y envía varias sesiones en una sola ejecución. | Cargar varias sesiones de golpe (el mes del club). |
| [create_club_5x1000_progresivo.py](create_club_5x1000_progresivo.py) | Pasos generados en bucle, con ritmo que baja en cada serie y descripción por paso. | Series progresivas o con ritmos distintos en cada repetición. |
| [create_zara_race.py](create_zara_race.py) | Un paso por km con ritmo y descripción del tramo, y un último paso abierto hasta pulsar vuelta (`lap.button`). | Planes de carrera km a km. |

## Piezas comunes

- **Ritmo objetivo:** `PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", …}` y `pace_to_mps(min, seg, "km")`. `target_value_one` es el ritmo lento y `target_value_two` el rápido.
- **Pasos:** `create_warmup_step`, `create_distance_interval_step`, `create_recovery_step`, `create_cooldown_step`, `create_repeat_group`.
- **Subir, programar y enviar:** `api.upload_running_workout(w)`, `api.schedule_workout(wid, "AAAA-MM-DD")`, `api.push_workout_to_device(wid)`.
- **Tokens:** `ROOT = Path(__file__).resolve().parents[2]` y `ROOT / ".garmin_tokens"`. Los tokens están en la raíz del proyecto.

## Cómo crear un entrenamiento nuevo

1. Copia el script de la tabla que más se parezca a lo que quieres, con un nombre nuevo en esta carpeta.
2. Cambia el nombre del entrenamiento, la fecha, los pasos y los ritmos.
3. Borra los IDs `ANTERIOR`/`ANTERIORES` salvo que de verdad quieras sustituir un entrenamiento existente, y en ese caso pon su ID real.
4. Ejecútalo sin opciones para comprobar que no tiene errores: debe salir con «no se ha tocado Garmin».
5. Cuando estés seguro, ejecútalo con `--ejecutar`:

   ```powershell
   .\.venv\Scripts\python.exe scripts\entrenamientos\create_mi_sesion.py --ejecutar
   ```

Con Claude, el skill `crear-entrenamiento-garmin` hace estos pasos y te pide confirmación antes del último.
