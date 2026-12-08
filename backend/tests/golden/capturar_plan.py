r"""Captura de referencia de las funciones de plan de coach.py (spec 0089, T015b, paso 2).

Se ejecuta UNA vez contra el código antiguo y guarda sus respuestas en casos_plan.json. Los tests del
dominio nuevo comparan con ese fichero: si coinciden, el traslado no cambia el resultado.

  .\.venv\Scripts\python.exe backend\tests\golden\capturar_plan.py
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
import coach  # noqa: E402

SALIDA = Path(__file__).with_name("casos_plan.json")
ETIQUETAS_KM = ["10K", "21K", "21,1", "5k", "42,195", "10", "21.1", "", "xx", "6,5K", "8 K"]
FECHAS = ["2026-12-01", "2026-12-01T18:00:00Z", "2026-12-01 18:36:21", "2027-03-07"]
ZONAS = [
    {},
    {"2026-12-02": {"t": "l"}},
    {"2026-12-02": {"t": "q"}, "2026-12-05": {"t": "l"}},
    {"2026-12-03": {"t": "q"}, "2026-12-04": {"t": "q"}, "2026-12-06": {"t": "l"}},
]
SEMANAS = [
    {"lunes": "2026-11-30", "clave": "series"},
    {"lunes": "2026-11-30", "clave": "Mié: series de 1000"},
    {"lunes": "2026-11-30", "clave": "Lun: rodaje"},
    {"lunes": "2026-11-30", "clave": "Vie: tempo"},
    {"lunes": "2026-12-07", "clave": "Dom: fondo"},
]


def capturar():
    casos = {"km": {}, "fecha": {}, "larga": [], "clave": []}
    for e in ETIQUETAS_KM:
        casos["km"][e] = coach._race_km(e)
    for f in FECHAS:
        casos["fecha"][f] = coach._d(f).isoformat()
    for i, dias in enumerate(ZONAS):
        for s in SEMANAS:
            w = {**s, "larga": 12}
            casos["larga"].append({"zona": i, "semana": s["lunes"], "resultado": coach._fecha_larga(w, {"dias": dias}).isoformat()})
            dia, texto = coach._sesion_clave(s, {"dias": dias})
            casos["clave"].append({"zona": i, "semana": s["clave"], "dia": dia, "texto": texto})
    return casos


if __name__ == "__main__":
    SALIDA.write_text(json.dumps(capturar(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"casos escritos: {SALIDA.name}")
