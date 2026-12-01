"""Crea en Garmin las cinco sesiones de pista de diciembre de 2026 (miércoles 2, 9, 16, 23 y 30).
Calentamiento (con la técnica de carrera dentro) y enfriamiento terminan al pulsar LAP. Las series llevan ritmo objetivo
(±5 s/km; el 200, ±10) y el tiempo de cada repetición en su descripción. El 23 es el test VAM:
paso abierto hasta LAP, sin ritmo, con el protocolo pendiente de confirmar."""
from garmin_comun import proteger, conectar, rango, subir
from garminconnect.workout import (ExecutableStep, create_distance_interval_step, create_recovery_step,
                                   create_repeat_group)

LAP = {"conditionTypeId": 1, "conditionTypeKey": "lap.button", "displayOrder": 1, "displayable": True}
SIN = {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target", "displayOrder": 1}
TIPOS = {"calentamiento": (1, "warmup"), "enfriamiento": (2, "cooldown"), "serie": (3, "interval")}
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

    def serie(self, metros, m, s, d, tiempo):
        st = create_distance_interval_step(float(metros), self.orden(), **rango(m, s, d))
        st.description = f"{metros} m en {tiempo} ({m}:{s:02d}/km)"
        return st

    def rec(self, segundos):
        st = create_recovery_step(float(segundos), self.orden())
        st.description = f"Recuperación {segundos // 60}:{segundos % 60:02d}"
        return st

    def grupo(self, veces, hacer, saltar_ultima=True):
        orden = self.orden()
        return create_repeat_group(veces, hacer(), step_order=orden, skip_last_rest_step=saltar_ultima)


def sesion(cuerpo):
    """Calentamiento hasta LAP + cuerpo + enfriamiento hasta LAP. La técnica va dentro del calentamiento:
    el usuario no quiere un segundo LAP antes de las series."""
    p = Pasos()
    pasos = [p.lap("calentamiento", "Calentamiento (con la técnica de carrera): pulsa LAP al terminar")]
    pasos += cuerpo(p)
    pasos.append(p.lap("enfriamiento", "Enfriamiento: pulsa LAP al terminar"))
    return pasos


def mixtas(p):
    return [p.serie(1500, 5, 25, 5, "8:08 (8:00-8:15)"), p.rec(150),
            p.grupo(2, lambda: [p.serie(1000, 5, 15, 5, "5:15 (5:10-5:20)"), p.rec(120)], False),
            p.grupo(3, lambda: [p.serie(500, 5, 0, 5, "2:30 (2:27-2:33)"), p.rec(90)], False),
            p.grupo(4, lambda: [p.serie(400, 4, 50, 5, "1:56 (1:54-1:58)"), p.rec(60)])]


def bloques(p):
    return [p.grupo(3, lambda: [p.serie(1000, 5, 15, 5, "5:15 (5:12-5:20)"), p.rec(120),
                                p.serie(500, 5, 0, 5, "2:30 (2:28-2:33)"), p.rec(105),
                                p.serie(200, 4, 35, 10, "55 s (53-57 s)"), p.rec(150)])]


def largas(p):
    return [p.grupo(6, lambda: [p.serie(1000, 5, 20, 5, "5:20 (5:17-5:23)"), p.rec(120)])]


def test_vam(p):
    return [p.lap("serie", "Test VAM: protocolo y duración pendientes de confirmar. Pulsa LAP al terminar")]


def cortas(p):
    return [p.grupo(8, lambda: [p.serie(500, 5, 0, 5, "2:30 (2:28-2:33)"), p.rec(90)])]


BASE = CALENT + ENFRI
SESIONES = [
    ("Pista 2/12 Series mixtas", "2026-12-02", mixtas,
     BASE + 488 + 150 + 2 * (315 + 120) + 3 * (150 + 90) + 4 * (116 + 60) - 60),
    ("Pista 9/12 Bloques 1000+500+200", "2026-12-09", bloques, BASE + 3 * (315 + 120 + 150 + 105 + 55 + 150) - 150),
    ("Pista 16/12 6x1000", "2026-12-16", largas, BASE + 6 * (320 + 120) - 120),
    ("Pista 23/12 Test VAM", "2026-12-23", test_vam, BASE + 900),
    ("Pista 30/12 8x500", "2026-12-30", cortas, BASE + 8 * (150 + 90) - 90),
]

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()

for nombre, fecha, cuerpo, dur in SESIONES:
    subir(api, nombre, fecha, sesion(cuerpo), dur)
