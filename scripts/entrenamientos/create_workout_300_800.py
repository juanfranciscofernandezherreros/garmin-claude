"""Crea 5x(300 m + 800 m) con ritmos objetivo basados en el historial, lo programa y lo envía al reloj."""
from garmin_comun import proteger, conectar, ritmo, borrar, subir
from garminconnect.workout import (create_warmup_step, create_cooldown_step, create_distance_interval_step,
                                   create_recovery_step, create_repeat_group)

FECHA = "2026-11-18"  # miércoles
ANTERIOR = 1764251340  # OBSOLETO: entrenamiento ya borrado, no reutilizar · versión intensa (5 rondas), se borra antes de crear la conservadora

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, [ANTERIOR])

rep = create_repeat_group(4, [
    create_distance_interval_step(300.0, 1, **ritmo((5, 0), (4, 40))),    # 300 m a 4:40-5:00/km
    create_recovery_step(90.0, 2),                                         # 1:30 entre 300 y 800
    create_distance_interval_step(800.0, 3, **ritmo((5, 30), (5, 10))),   # 800 m a 5:10-5:30/km
    create_recovery_step(120.0, 4),                                        # 2 min entre bloques
], step_order=2, skip_last_rest_step=True)

subir(api, "4x(300+800) suave", FECHA, [create_warmup_step(900.0, 1), rep, create_cooldown_step(600.0, 3)],
      900 + 4 * (87 + 90 + 254 + 120) - 120 + 600)
