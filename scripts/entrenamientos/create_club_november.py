"""Sustituye en Garmin los entrenamientos antiguos por las sesiones del club de noviembre.
Borra: 4x(300+800) suave (18/11) y 10x400m (2/12). Crea: 5x(300+500) el 18/11 y 5x1000 el 25/11."""
from garmin_comun import proteger, conectar, ritmo, borrar, subir
from garminconnect.workout import (create_warmup_step, create_cooldown_step, create_distance_interval_step,
                                   create_recovery_step, create_repeat_group)

ANTERIORES = [1764253467, 1764242754]  # OBSOLETO: entrenamientos ya borrados, no reutilizar

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, ANTERIORES)


def sesion(bloque):
    """Calentamiento de 15 min + bloque + enfriamiento de 10 min."""
    return [create_warmup_step(900.0, 1), bloque, create_cooldown_step(600.0, 3)]


subir(api, "Club 5x(300+500)", "2026-11-18", sesion(create_repeat_group(5, [
    create_distance_interval_step(300.0, 1, **ritmo((5, 5), (4, 50))),
    create_recovery_step(90.0, 2),
    create_distance_interval_step(500.0, 3, **ritmo((5, 30), (5, 15))),
    create_recovery_step(120.0, 4),
], step_order=2, skip_last_rest_step=True)), 900 + 5 * (90 + 90 + 160 + 120) - 120 + 600)

subir(api, "Club 5x1000", "2026-11-25", sesion(create_repeat_group(5, [
    create_distance_interval_step(1000.0, 1, **ritmo((5, 45), (5, 35))),
    create_recovery_step(120.0, 2),
], step_order=2, skip_last_rest_step=True)), 900 + 5 * (340 + 120) - 120 + 600)
