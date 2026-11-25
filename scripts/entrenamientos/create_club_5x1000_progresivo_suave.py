"""Sustituye en Garmin el «Club 5x1000 progresivo» del 25/11 por una versión 10 s más suave: de 6:05–6:15 a 5:25–5:35 /km."""
from garmin_comun import proteger, conectar, rango, borrar, subir
from garminconnect.workout import (create_warmup_step, create_cooldown_step, create_distance_interval_step,
                                   create_recovery_step)

ANTERIOR = 1769548640  # OBSOLETO tras ejecutarse el 25/11/2026: «Club 5x1000 progresivo» de 6:00 a 5:20, no reutilizar
SERIES = [(6, 10), (6, 0), (5, 50), (5, 40), (5, 30)]  # centro de cada rango (±5 s): 6:05–6:15 … 5:25–5:35
RECUP = 105.0  # 1:45 trotando

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, [ANTERIOR])

pasos, o = [create_warmup_step(900.0, 1)], 2
for i, (m, s) in enumerate(SERIES, 1):
    st = create_distance_interval_step(1000.0, o, **rango(m, s))
    t = m * 60 + s
    st.description = f"Serie {i}: {(t - 5) // 60}:{(t - 5) % 60:02d}–{(t + 5) // 60}:{(t + 5) % 60:02d} /km"
    pasos.append(st)
    o += 1
    if i < len(SERIES):
        pasos.append(create_recovery_step(RECUP, o))
        o += 1
pasos.append(create_cooldown_step(600.0, o))

dur = 900 + sum(m * 60 + s for m, s in SERIES) + RECUP * (len(SERIES) - 1) + 600
subir(api, "Club 5x1000 progresivo", "2026-11-25", pasos, dur)
