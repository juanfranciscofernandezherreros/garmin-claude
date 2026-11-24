"""Plan de carrera de Zara 10K (22/11/2026) km a km según las cotas oficiales publicadas por ABC (20/11/2026):
salida 718 m, meta 574 m. Km 1 -13 m, km 3 -15, km 4 -12, km 5-6 -14, km 7 -16, km 8 -38 (-3,8 %), km 10 +4.
Km 1-9 de 1000 m; km 10 partido en 600 m a ritmo + final abierto a tope (el GPS suele medir algo más de 10 km)."""
from garmin_comun import proteger, conectar, rango, borrar, subir
from garminconnect.workout import ExecutableStep, create_distance_interval_step

KMS = [  # (min, s, descripción)
    (6, 0, "Km 1 Castellana-Cuzco-Alberto Alcocer-Padre Damian: -13 m, giros y gente"),
    (5, 42, "Km 2 Padre Damian-Paseo de la Habana: bajada"),
    (5, 38, "Km 3 Castellana-Nuevos Ministerios-San Juan de la Cruz: -15 m"),
    (5, 36, "Km 4 Castellana-Gregorio Maranon-Emilio Castelar: -12 m"),
    (5, 35, "Km 5 Colon-Recoletos: bajada suave"),
    (5, 34, "Km 6 Cibeles-Prado-Neptuno: bajada suave"),
    (5, 30, "Km 7 Neptuno-Atocha-Santa Maria de la Cabeza: -16 m"),
    (5, 18, "Km 8 Santa Maria de la Cabeza-Embajadores: -38 m (-3,8 %), el mas rapido"),
    (5, 28, "Km 9 Embajadores-Legazpi-Chopera"),
]
ANTERIORES = [1768933028]  # OBSOLETO: entrenamiento ya borrado, no reutilizar

# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
proteger(__doc__, __file__)
api = conectar()
borrar(api, ANTERIORES)

pasos = []
for i, (m, s, desc) in enumerate(KMS, 1):
    st = create_distance_interval_step(1000.0, i, **rango(m, s))
    st.description = desc
    pasos.append(st)
st = create_distance_interval_step(600.0, 10, **rango(5, 32))
st.description = "Km 10 Chopera-Yeserias: +4 m, repecho final. Aguanta"
pasos.append(st)
pasos.append(ExecutableStep(  # último paso abierto: termina al pulsar vuelta
    stepOrder=11, stepType={"stepTypeId": 3, "stepTypeKey": "interval", "displayOrder": 3},
    endCondition={"conditionTypeId": 1, "conditionTypeKey": "lap.button", "displayOrder": 1, "displayable": True},
    targetType={"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target", "displayOrder": 1},
    description="Ultimos 400 m: a tope hasta la meta"))

subir(api, "Zara 10K km a km", "2026-11-22", pasos, 3353)
