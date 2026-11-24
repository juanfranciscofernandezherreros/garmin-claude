"""Sustituye en Garmin el «Club 5x1000» del 25/11 por la versión progresiva: de 6:00 a 5:20 /km, 10 s más rápido cada serie."""
from garmin_comun import proteger, conectar, rango, borrar, subir
from garminconnect.workout import (create_warmup_step, create_cooldown_step, create_distance_interval_step,
                                   create_recovery_step)

ANTERIOR = 1764317494  # OBSOLETO: entrenamiento ya borrado, no reutilizar · Club 5x1000 a 5:35–5:45
SERIES = [(6, 0), (5, 50), (5, 40), (5, 30), (5, 20)]
RECUP = 105.0  # 1:45 trotando

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, [ANTERIOR])

pasos, o = [create_warmup_step(900.0, 1)], 2
for i, (m, s) in enumerate(SERIES, 1):
    st = create_distance_interval_step(1000.0, o, **rango(m, s))
    st.description = f"Serie {i}: {m}:{s:02d} /km"
    pasos.append(st)
    o += 1
    if i < len(SERIES):
        pasos.append(create_recovery_step(RECUP, o))
        o += 1
pasos.append(create_cooldown_step(600.0, o))

dur = 900 + sum(m * 60 + s for m, s in SERIES) + RECUP * (len(SERIES) - 1) + 600
subir(api, "Club 5x1000 progresivo", "2026-11-25", pasos, dur)
