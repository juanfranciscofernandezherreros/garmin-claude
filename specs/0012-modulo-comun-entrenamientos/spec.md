# 0012 — Módulo común para los scripts de entrenamientos (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0002/B2 (extraer las funciones repetidas de los scripts a un módulo común)
- **Afecta a:** `scripts/entrenamientos/` (los 5 scripts, un módulo nuevo y su README), skill `crear-entrenamiento-garmin`, `.claude/rules/python.md`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los 5 scripts de `scripts/entrenamientos/` repiten el mismo código:
- la protección `--ejecutar` (5 líneas, en los 5);
- el login con `ROOT / ".garmin_tokens"` (en los 5);
- la constante `PACE` (en 4) y `RUN` (en 2; en los otros 3 va escrita en línea);
- el rango de ritmo, con tres nombres distintos: `rango(m, s, d)` (2 scripts), `t(slow, fast)` y `target(slow, fast)`;
- el borrado de entrenamientos anteriores, unas veces con `try` y otras sin él;
- la secuencia crear → subir → programar → enviar al reloj (en los 5).

Un script nuevo copia todo esto, y si cambia algo (la ruta de los tokens, el formato del ritmo) hay que tocarlo en cinco sitios.

## Objetivo

Un script de entrenamiento nuevo solo describe **el entrenamiento** (nombre, fecha, pasos y ritmos). Lo demás lo pone un módulo común.

## Alcance

**Incluye:**
- Módulo nuevo `scripts/entrenamientos/garmin_comun.py` con:
  - `proteger(doc, fichero)`: la protección `--ejecutar`;
  - `conectar()`: login con los tokens de la raíz;
  - `PACE`, `RUN`;
  - `ritmo(lento, rapido)`: rango entre dos ritmos `(min, seg)` (sustituye a `t` y `target`);
  - `rango(m, s, d=5)`: rango centrado en un ritmo, ±`d` segundos;
  - `borrar(api, ids)`: borra con `try` y avisa si falla;
  - `subir(api, nombre, fecha, pasos, duracion)`: crea el `RunningWorkout`, lo sube, lo programa y lo envía; devuelve el id.
- Los 5 scripts reescritos con el módulo. **Envían a Garmin exactamente lo mismo que antes** (mismos pasos, ritmos, nombres, fechas e IDs).
- README de la carpeta, skill `crear-entrenamiento-garmin` y regla `python.md`: un script nuevo usa el módulo.
- `ARQUITECTURA.md` y `CHANGELOG.md`.

**No incluye:**
- Cambiar ningún entrenamiento, fecha, ritmo ni ID.
- Ejecutar nada contra Garmin.
- `assign_novablast.py` (backlog 0002/B1).
- Un generador de entrenamientos desde `plan.json`.

## Criterios de aceptación

- [x] CA1 — `garmin_comun.py` existe con las funciones y constantes del alcance, y ningún script repite la protección, el login, `PACE`, `RUN` ni las funciones de ritmo.
- [x] CA2 — Cada script ejecutado **sin** `--ejecutar` sale con su descripción y «no se ha tocado Garmin», como antes.
- [x] CA3 — Con un Garmin falso (ver Verificación), cada script hace **las mismas llamadas con los mismos datos** antes y después del cambio: IDs borrados, JSON de cada entrenamiento subido, fechas programadas y envíos. Se compara por huella SHA-256.
- [x] CA4 — Durante la verificación no sale ninguna conexión de red (sockets bloqueados).
- [x] CA5 — README de la carpeta, skill `crear-entrenamiento-garmin`, regla `python.md` y `ARQUITECTURA.md` explican el módulo y que un script nuevo lo usa.
- [x] CA6 — `0002/B2` queda `hecho (spec 0012, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```python
# scripts/entrenamientos/garmin_comun.py
ROOT = Path(__file__).resolve().parents[2]
PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6}
RUN = {"sportTypeId": 1, "sportTypeKey": "running"}

def proteger(doc, fichero): ...       # sale si falta --ejecutar
def conectar(): ...                   # Garmin() + login(ROOT / ".garmin_tokens")
def ritmo(lento, rapido): ...         # ((m, s), (m, s)) -> dict target_type/value_one/value_two
def rango(m, s, d=5): ...             # rango centrado: ±d segundos alrededor de m:s
def borrar(api, ids): ...             # delete_workout con try, imprime el resultado
def subir(api, nombre, fecha, pasos, duracion): ...  # upload + schedule + push, devuelve wid
```

Un script queda así:

```python
"""Descripción."""
from garmin_comun import proteger, conectar, rango, subir
from garminconnect.workout import create_warmup_step, ...

proteger(__doc__, __file__)
api = conectar()
pasos = [...]
subir(api, "Nombre", "AAAA-MM-DD", pasos, duracion)
```

- El import `from garmin_comun import …` funciona porque Python pone la carpeta del script en la ruta de búsqueda al lanzarlo con `python scripts/entrenamientos/x.py`.
- `proteger()` va **antes** de `conectar()`: sin `--ejecutar` no se crea el cliente de Garmin.
- **Cambio de comportamiento menor:** `create_workout_300_800.py` y `create_club_november.py` borraban sin `try`; con `borrar()`, si el borrado falla avisan y siguen. Los IDs ya no existen y los scripts no se ejecutan con `--ejecutar`, así que no tiene efecto práctico. Los mensajes que imprimen pueden cambiar de texto; los datos enviados, no.
- **Descartado:** un paquete instalable o mover el módulo a la raíz. El módulo solo lo usan estos scripts.

## Riesgos y datos sensibles

- **Escribir en Garmin por error.** La verificación de CA3 ejecuta los scripts con `--ejecutar`, pero con `garminconnect.Garmin` sustituida por una clase falsa que solo anota las llamadas, y con los sockets bloqueados (CA4). Si la sustitución fallara, el bloqueo de red impide cualquier conexión. El arnés vive en el scratchpad, no en el repositorio.
- **Cambiar un entrenamiento sin querer** (un ritmo, un orden de paso): lo detecta CA3 al comparar el JSON exacto de cada subida.
- Sin datos personales: los scripts tienen ritmos y fechas de sesiones, ya versionados desde la spec 0002.

## Verificación

- CA1: lectura y `grep` de `--ejecutar`, `garmin_tokens`, `PACE =`, `def t(`, `def target(`, `def rango(` en los scripts.
- CA2: ejecutar cada script sin opciones y leer la salida.
- CA3, CA4: arnés en el scratchpad que bloquea `socket`, sustituye `garminconnect.Garmin` por un falso que anota las llamadas y ejecuta cada script con `runpy` y `--ejecutar`. Se guardan las huellas antes del cambio y se comparan después.
- CA5: lectura.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada, implementada y cerrada. CA1–CA6 y CA-cierre verificados: 5 de 5 huellas iguales con el arnés, red bloqueada comprobada, salida sin `--ejecutar` correcta.
