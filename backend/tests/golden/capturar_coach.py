r"""Captura de referencia de coach() con variantes de la forma, la recuperación y la última carrera
(spec 0089, T015c). Se ejecuta antes de extraer los cálculos; el test compara después.

  .\.venv\Scripts\python.exe backend\tests\golden\capturar_coach.py
"""
import copy
import json
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
for carpeta in (str(RAIZ), str(RAIZ / "backend")):
    if carpeta not in sys.path:
        sys.path.insert(0, carpeta)

SALIDA = Path(__file__).with_name("casos_coach.json")
HOY = date(2026, 12, 8)
BASE = json.loads((Path(__file__).with_name("referencia.json")).read_text(encoding="utf-8"))


def variantes():
    """Cada variante cambia una parte de la entrada de coach(); el resto es la referencia sintética."""
    base_h = BASE["PL"]["health"]
    out = {"base": {}}

    def con(nombre, cambio):
        out[nombre] = cambio

    def h_sueno(valores):
        return [{**h, "sueno_h": v, "sueno_pts": 70} for h, v in zip(base_h, valores)]

    con("sueno_corto", {"health": h_sueno([5.0, 5.5, 6.0, 5.2, 5.9, 6.1, 4.9, 5.0, 5.8, 6.2, 5.1, 5.4, 6.0, 5.3])})
    con("sueno_sin_datos", {"health": h_sueno([None, None, None, 7.0, 7.1, None, None, 7.2, 7.4, 7.0, None, 7.1, 7.3, 7.2])})
    con("sueno_bueno", {"health": h_sueno([7.5] * 14)})
    con("vfc_baja", {"health": [{**h, "vfc_estado": "LOW"} for h in base_h]})
    con("vfc_sin_estado", {"health": [{**h, "vfc_estado": None} for h in base_h]})
    con("pulso_sube", {"health": [{**h, "fc_reposo": 48 + (i * 2)} for i, h in enumerate(base_h)]})
    con("pulso_baja", {"health": [{**h, "fc_reposo": 60 - (i % 3)} for i, h in enumerate(base_h)]})
    con("vo2_sin", {"vo2": []})
    con("vo2_uno", {"vo2": [{"fecha": "2026-12-01", "valor": 50.2}]})
    con("vo2_sube", {"vo2": [{"fecha": "2026-09-01", "valor": 47.0}, {"fecha": "2026-10-15", "valor": 48.5},
                             {"fecha": "2026-12-01", "valor": 51.0}]})
    con("vo2_baja", {"vo2": [{"fecha": "2026-09-01", "valor": 52.0}, {"fecha": "2026-12-01", "valor": 49.0}]})
    con("pred_sin", {"pred": []})
    con("pred_sin_media", {"pred": [{"fecha": "2026-12-01", "t5k": 1300, "t10k": 2750, "media": None, "maraton": 13000}]})
    con("pred_mejora", {"pred": [{"fecha": "2026-08-01", "t5k": 1400, "t10k": 2950, "media": 6600, "maraton": 14000},
                                 {"fecha": "2026-12-01", "t5k": 1320, "t10k": 2800, "media": 6200, "maraton": 13200}]})
    con("peso_vacio", {"weight": {"series": []}})
    con("peso_bajo_meta", {"weight": {"series": [{"fecha": "2026-12-01", "kg": 69.8}]}})
    con("peso_sin_cambio", {"weight": {"series": [{"fecha": "2026-11-25", "kg": 70.6}, {"fecha": "2026-12-07", "kg": 70.7}]}})
    con("peso_baja", {"weight": {"series": [{"fecha": "2026-11-20", "kg": 72.4}, {"fecha": "2026-11-30", "kg": 71.6},
                                            {"fecha": "2026-12-07", "kg": 71.0}]}})
    con("peso_sube", {"weight": {"series": [{"fecha": "2026-11-20", "kg": 70.0}, {"fecha": "2026-12-07", "kg": 70.9}]}})
    con("peso_hace_meses", {"weight": {"series": [{"fecha": "2026-05-01", "kg": 76.2}, {"fecha": "2026-12-07", "kg": 70.4}]}})
    con("pred_tres", {"pred": [{"fecha": "2026-08-01", "t5k": 1400, "t10k": 2950, "media": 6600, "maraton": 14000},
                               {"fecha": "2026-10-20", "t5k": 1350, "t10k": 2850, "media": 6400, "maraton": 13600},
                               {"fecha": "2026-12-01", "t5k": 1320, "t10k": 2800, "media": 6200, "maraton": 13200}]})
    return out


def ejecutar(cambio):
    from app.domain.calculations.resumen import coach
    plan = copy.deepcopy(BASE["PL"])
    plan.update({k: v for k, v in cambio.items()})
    rows = copy.deepcopy(BASE["D"])
    det = copy.deepcopy(BASE["X"])
    salida = coach(rows, det, plan, today=HOY, lthr=170)
    return json.loads(json.dumps(salida, ensure_ascii=False, sort_keys=True, default=str))


def capturar():
    return {nombre: ejecutar(cambio) for nombre, cambio in variantes().items()}


if __name__ == "__main__":
    datos = capturar()
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    print(f"casos de coach escritos: {SALIDA.name} ({len(datos)} variantes)")
