"""Sustituye en Garmin la sesión del club del 16/12/2026 («Club: 6×1000 (club)», sin ritmos) por la versión conservadora
que pidió el usuario por la fatiga acumulada de carreras: 6×1000 en pista de 5:55 a 5:35–5:40 /km, progresando 5 s
por serie hasta la 4.ª y sosteniendo después (vueltas de 400 m de 2:22 a 2:14–2:16). Recuperación 2:00 trotando (la del club);
calentamiento y enfriamiento hasta pulsar LAP. Mismo nombre que en el plan para que la comparación plan-Garmin
(spec 0100) las empareje. Los tiempos están también en `dias` 2026-12-16 del plan: si cambian allí, cámbialos aquí."""
from garmin_comun import proteger, conectar, ritmo, borrar, subir
from garminconnect.workout import ExecutableStep, create_distance_interval_step, create_recovery_step

ANTERIOR = 1795346123  # la primera versión de este script (2:30 de recuperación); antes, 1793574848 del 14/12 sin ritmos
LAP = {"conditionTypeId": 1, "conditionTypeKey": "lap.button", "displayOrder": 1, "displayable": True}
SIN = {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target", "displayOrder": 1}
TIPOS = {"calentamiento": (1, "warmup"), "enfriamiento": (2, "cooldown")}
CALENT, ENFRI = 1500, 600  # estimación para la duración total (los pasos acaban con LAP)
RECUP = 120  # 2:00 trotando, la del club
# (lento, rápido) en min:seg /km de cada 1000
SERIES = [((5, 58), (5, 52)), ((5, 53), (5, 47)), ((5, 48), (5, 42)), ((5, 43), (5, 37)), ((5, 43), (5, 37)),
          ((5, 40), (5, 35))]
TEXTOS = ["5:55 · vuelta 2:22 · 200 m 1:11 · 600 m 3:33", "5:50 · vuelta 2:20 · 200 m 1:10 · 600 m 3:30",
          "5:45 · vuelta 2:18 · 200 m 1:09 · 600 m 3:27", "5:40 · vuelta 2:16 · 200 m 1:08 · 600 m 3:24",
          "5:40 · vuelta 2:16 · 200 m 1:08 · 600 m 3:24 (no bajes más)",
          "5:35–5:40 · vuelta 2:14–2:16 · solo a 2:14 si vas sobrado"]


class Pasos:
    """Numera los pasos de forma correlativa."""

    def __init__(self):
        self.n = 0

    def orden(self):
        self.n += 1
        return self.n

    def lap(self, tipo, texto):
        i, clave = TIPOS[tipo]
        return ExecutableStep(stepOrder=self.orden(), stepType={"stepTypeId": i, "stepTypeKey": clave, "displayOrder": i},
                              endCondition=LAP, targetType=SIN, description=texto)


p = Pasos()
pasos = [p.lap("calentamiento", "2 km suaves, movilidad y 3 rectas de 20 s: pulsa LAP al terminar")]
for i, ((lento, rapido), texto) in enumerate(zip(SERIES, TEXTOS), 1):
    st = create_distance_interval_step(1000.0, p.orden(), **ritmo(lento, rapido))
    st.description = f"Serie {i}: {texto}"
    pasos.append(st)
    if i < len(SERIES):
        rec = create_recovery_step(float(RECUP), p.orden())
        rec.description = "Recuperación 2:00 trotando muy suave"
        pasos.append(rec)
pasos.append(p.lap("enfriamiento", "1–2 km suaves: pulsa LAP al terminar"))

dur = CALENT + ENFRI + sum(m * 60 + s for (m, s), _ in SERIES) - 15 + RECUP * (len(SERIES) - 1)

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, [ANTERIOR])
subir(api, "Club: 6×1000 (club)", "2026-12-16", pasos, dur)
