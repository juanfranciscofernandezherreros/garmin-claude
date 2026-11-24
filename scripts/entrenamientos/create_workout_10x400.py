"""Crea en Garmin Connect el entrenamiento 10x400 m, lo programa y lo envía al reloj."""
from garmin_comun import proteger, conectar, subir
from garminconnect.workout import (create_warmup_step, create_distance_interval_step, create_recovery_step,
                                   create_cooldown_step, create_repeat_group)

FECHA = "2026-11-30"

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()

pasos = [
    create_warmup_step(900.0, step_order=1),                       # 15 min calentamiento
    create_repeat_group(10, [
        create_distance_interval_step(400.0, step_order=1),        # 400 m rápidos
        create_recovery_step(90.0, step_order=2),                  # 90 s recuperación
    ], step_order=2, skip_last_rest_step=True),
    create_cooldown_step(600.0, step_order=3),                     # 10 min enfriamiento
]
subir(api, "10x400m", FECHA, pasos, 900 + 10 * 100 + 9 * 90 + 600)
