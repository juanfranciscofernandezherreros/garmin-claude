# Scripts de entrenamientos (referencia)

Ejemplos reales de cómo crear un entrenamiento en Garmin Connect con la biblioteca `garminconnect`, programarlo en una fecha y enviarlo al reloj. Se usan como **plantilla** para crear sesiones nuevas.

> **No se ejecutan tal cual.** Cada script sale sin tocar Garmin salvo que se lance con `--ejecutar`. Las fechas son pasadas y los IDs que borran (`ANTERIOR`, `ANTERIORES`…) son de entrenamientos ya eliminados: están marcados como `OBSOLETO`.

## Qué enseña cada script

| Script | Patrón | Úsalo para |
|---|---|---|
| [create_workout_10x400.py](create_workout_10x400.py) | Calentamiento + grupo de repetición (`create_repeat_group`) + enfriamiento, sin ritmo objetivo. | Series cortas repetidas (10x400, 8x200…). El más sencillo. |
| [create_workout_300_800.py](create_workout_300_800.py) | Grupo con dos distancias distintas y ritmo objetivo por paso (`pace.zone`). Borra antes una versión anterior. | Series combinadas con ritmos diferentes (300+800, 400+200…). |
| [create_club_november.py](create_club_november.py) | Varias llamadas a `subir()` en una sola ejecución, con una función `sesion()` que añade calentamiento y enfriamiento. | Cargar varias sesiones de golpe (el mes del club). |
| [create_club_5x1000_progresivo.py](create_club_5x1000_progresivo.py) | Pasos generados en bucle, con ritmo que baja en cada serie y descripción por paso. | Series progresivas o con ritmos distintos en cada repetición. |
| [create_club_5x1000_progresivo_suave.py](create_club_5x1000_progresivo_suave.py) | La misma sesión 10 s más suave (6:05–6:15 a 5:25–5:35), con el rango de cada serie en su descripción. Sustituyó al anterior el 25/11. | Rehacer un entrenamiento ya enviado con otros ritmos. |
| [create_pista_diciembre.py](create_pista_diciembre.py) | Cinco sesiones de una vez. Calentamiento (con la técnica dentro) y enfriamiento terminan al pulsar LAP; series en grupos de repetición con ritmo objetivo y el tiempo de cada repetición en la descripción; un paso abierto hasta LAP para un test sin ritmo. Ejecutado el 1/12. | Sesiones de pista con partes manuales (LAP) y tests. |
| [create_pista_9_12_suave.py](create_pista_9_12_suave.py) | Sustituye la pista del 9/12 por la versión suave del plan: mismos bloques y recuperaciones, ritmos como rango (`ritmo(lento, rápido)`) copiados de `dias` del plan. Ejecutado el 3/12. | Dejar en Garmin una sesión igual que el plan cuando el plan cambia los ritmos. |
| [create_pista_16_12_suave.py](create_pista_16_12_suave.py) | Series con un ritmo distinto en cada una (progresan y luego se sostienen), sin grupo de repetición; recuperación tras cada serie salvo la última y el tiempo por vuelta de pista en la descripción. Sustituye la sesión del club del 16/12 manteniendo su nombre. | Series progresivas en pista con los pasos por vuelta en el reloj. |
| [create_zara_race.py](create_zara_race.py) | Un paso por km con ritmo y descripción del tramo, y un último paso abierto hasta pulsar vuelta (`lap.button`). | Planes de carrera km a km. |

## Módulo común: `garmin_comun.py`

Todo lo que no es el entrenamiento en sí está en [garmin_comun.py](garmin_comun.py) (spec 0012). Los scripts lo importan:

```python
from garmin_comun import proteger, conectar, ritmo, rango, borrar, subir

proteger(__doc__, __file__)   # sin --ejecutar sale con «no se ha tocado Garmin»
api = conectar()              # login con los tokens de la raíz (ROOT / ".garmin_tokens")
borrar(api, [ID])             # opcional: sustituir un entrenamiento existente
subir(api, "Nombre", "AAAA-MM-DD", pasos, duracion_en_segundos)  # sube, programa y envía al reloj
```

| Pieza | Qué hace |
|---|---|
| `proteger(doc, fichero)` | Sale sin tocar Garmin salvo que se lance con `--ejecutar`. Va siempre antes de `conectar()`. |
| `conectar()` | Crea el cliente de Garmin con la sesión de `.garmin_tokens` (la crea `backend/app/cli/garmin_login.py`). |
| `ritmo((m, s), (m, s))` | Ritmo objetivo entre un ritmo lento y uno rápido, por km. |
| `rango(m, s, d=5)` | Ritmo objetivo centrado en `m:s` /km, ±`d` segundos. |
| `borrar(api, ids)` | Borra entrenamientos por id; si uno falla, avisa y sigue. |
| `subir(api, nombre, fecha, pasos, duracion)` | Crea el entrenamiento de carrera, lo sube, lo programa y lo envía. Devuelve el id. |
| `PACE`, `RUN`, `ROOT` | Tipo de objetivo «ritmo», deporte «carrera» y raíz del proyecto. |

Los **pasos** se siguen creando con la biblioteca: `create_warmup_step`, `create_distance_interval_step`, `create_recovery_step`, `create_cooldown_step`, `create_repeat_group` (de `garminconnect.workout`), con `**ritmo(...)` o `**rango(...)` para el objetivo.

## Comprobar que los scripts siguen enviando lo mismo

`comprobar.py entrenamientos` ejecuta cada `create_*.py` dentro de [arnes.py](arnes.py) (red bloqueada, Garmin falso) y compara la huella de las llamadas (borrados, entrenamientos, fechas y envíos) con [huellas.json](huellas.json). Úsalo después de cambiar `garmin_comun.py` o un script. Si el cambio es intencionado, `comprobar.py entrenamientos actualizar` guarda las huellas nuevas (spec 0020).

## Cómo crear un entrenamiento nuevo

1. Copia el script de la tabla que más se parezca a lo que quieres, con un nombre nuevo en esta carpeta.
2. Cambia el nombre del entrenamiento, la fecha, los pasos y los ritmos. Deja el import de `garmin_comun` y la llamada a `proteger()` antes de `conectar()`.
3. Borra los IDs `ANTERIOR`/`ANTERIORES` salvo que de verdad quieras sustituir un entrenamiento existente, y en ese caso pon su ID real.
4. Ejecútalo sin opciones para comprobar que no tiene errores: debe salir con «no se ha tocado Garmin».
5. Pruébalo sin Garmin con `comprobar.py entrenamientos`: lo ejecuta con `--ejecutar` dentro de [arnes.py](arnes.py), que bloquea la red y sustituye Garmin por uno falso. Si es correcto, guarda su huella:

   ```powershell
   .\.venv\Scripts\python.exe comprobar.py entrenamientos actualizar
   ```
6. Cuando estés seguro, ejecútalo con `--ejecutar`:

   ```powershell
   .\.venv\Scripts\python.exe scripts\entrenamientos\create_mi_sesion.py --ejecutar
   ```

Con Claude, pídelo en el chat: sigue estos pasos y te pide confirmación antes del último.
