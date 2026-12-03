"""Sustituye en Garmin la pista del 9/12/2026 («Bloques 1000+500+200») por la versión suave del plan:
1000 a 5:40–5:45, 500 a 5:20–5:30 y 200 a 4:55–5:10 /km (antes 5:15, 5:00 y 4:35, ±5 s). Mismos 3 bloques y
recuperaciones (2:00 tras el 1000, 1:45 tras el 500 y 2:30 entre bloques), calentamiento y enfriamiento hasta pulsar LAP.
Los ritmos salen de `dias` 2026-12-09 del plan: si cambian allí, hay que cambiarlos aquí."""
from garmin_comun import proteger, conectar, ritmo, borrar, subir
from garminconnect.workout import (ExecutableStep, create_distance_interval_step, create_recovery_step,
                                   create_repeat_group)

ANTERIOR = 1780175654  # «Pista 9/12 Bloques 1000+500+200» de create_pista_diciembre.py (5:15, 5:00 y 4:35 /km)
LAP = {"conditionTypeId": 1, "conditionTypeKey": "lap.button", "displayOrder": 1, "displayable": True}
SIN = {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target", "displayOrder": 1}
TIPOS = {"calentamiento": (1, "warmup"), "enfriamiento": (2, "cooldown")}
CALENT, ENFRI = 1500, 600  # estimación para la duración total (los pasos acaban con LAP)


class Pasos:
    """Numera los pasos de forma correlativa, también dentro de los grupos de repetición."""

    def __init__(self):
        self.n = 0

    def orden(self):
        self.n += 1
        return self.n

    def lap(self, tipo, texto):
        i, clave = TIPOS[tipo]
        return ExecutableStep(stepOrder=self.orden(), stepType={"stepTypeId": i, "stepTypeKey": clave, "displayOrder": i},
                              endCondition=LAP, targetType=SIN, description=texto)

    def serie(self, metros, lento, rapido, tiempo):
        st = create_distance_interval_step(float(metros), self.orden(), **ritmo(lento, rapido))
        st.description = f"{metros} m en {tiempo} ({rapido[0]}:{rapido[1]:02d}–{lento[0]}:{lento[1]:02d}/km)"
        return st

    def rec(self, segundos):
        st = create_recovery_step(float(segundos), self.orden())
        st.description = f"Recuperación {segundos // 60}:{segundos % 60:02d}"
        return st


p = Pasos()
pasos = [p.lap("calentamiento", "Calentamiento: 15 min suaves y técnica de carrera; pulsa LAP al terminar")]
orden = p.orden()
pasos.append(create_repeat_group(3, [p.serie(1000, (5, 45), (5, 40), "5:40-5:45"), p.rec(120),
                                     p.serie(500, (5, 30), (5, 20), "2:40-2:45"), p.rec(105),
                                     p.serie(200, (5, 10), (4, 55), "59-62 s, sin esprintar"), p.rec(150)],
                                 step_order=orden, skip_last_rest_step=True))
pasos.append(p.lap("enfriamiento", "Vuelta a la calma: unos 10 min suaves; pulsa LAP al terminar"))
DURACION = CALENT + ENFRI + 3 * (343 + 120 + 163 + 105 + 61 + 150) - 150

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, [ANTERIOR])
subir(api, "Pista 9/12 Bloques 1000+500+200 suave", "2026-12-09", pasos, DURACION)
