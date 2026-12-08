"""Instantánea reducida del reloj (spec 0089, T034; spec 0059): WatchSnapshot.

Sale del OfflineSnapshot, sin cálculos del plan: recorta, quita lo que las fuentes del reloj no tienen y no deja nulos.
"""
from datetime import date, timedelta

# Súbela si cambia el formato: tiene que coincidir con VERSION de connectiq/source/Datos.mc
VERSION = 1
SEMANAS = 5                # semana actual y 4 más: una fichero por semana para no pasar de la memoria del reloj
_COLOR_ESTADO = {"ok": 0x16A34A, "warn": 0xEAB308, "bad": 0xDC2626, "neutral": 0x94A3B8}


def _texto_reloj(s):
    """Texto para las fuentes del reloj: sin emojis ni signos que no tienen (–, −, comillas tipográficas)."""
    s = str(s or "").replace("–", "-").replace("—", "-").replace("−", "-").replace("“", "\"").replace("”", "\"")
    s = s.replace("‘", "'").replace("’", "'").replace("…", "...").replace("·", "-")
    s = "".join(c for c in s if ord(c) <= 0x24F)
    return " ".join(s.split())


def _num_reloj(v, d=1):
    """Número con coma, como fN() del dashboard; enteros sin decimales."""
    if v is None:
        return "-"
    v = float(v)
    return str(round(v)) if d == 0 or v == int(v) else f"{v:.{d}f}".replace(".", ",")


def _color_reloj(c):
    c = str(c or "")
    if c.startswith("#") and len(c) == 7:
        return int(c[1:], 16)
    return next((v for k, v in _COLOR_ESTADO.items() if k in c), _COLOR_ESTADO["neutral"])


def _tiempo_reloj(seg):
    seg = int(seg or 0)
    h, m, s = seg // 3600, seg // 60 % 60, seg % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def reloj(datos):
    """({nombre de fichero: contenido}, días) a partir del OfflineSnapshot (datos.json de la app nativa).

    hoy.json para la vista rápida, sem0…sem4.json con los días y sus pasos, y reloj.json con el Resumen, la semana,
    las carreras y la forma. Sin peso ni actividades y sin ningún nulo."""
    hoy = date.fromisoformat(datos["hoy"])
    lunes = hoy - timedelta(days=hoy.weekday())
    ficheros = {}
    por_fecha = {a["fecha"]: a for a in datos.get("agenda", [])}
    rapida, n = [], 0
    for s in range(SEMANAS):
        dias = []
        for i in range(7):
            f = (lunes + timedelta(days=7 * s + i)).isoformat()
            a = por_fecha.get(f)
            if not a:
                continue
            km = _num_reloj(a.get("km") or 0)
            dia = {"f": f, "t": a.get("tipo", ""), "ti": _texto_reloj(a.get("titulo")), "km": km,
                   "w": a.get("semana") or 0, "fa": _texto_reloj(a.get("fase")), "h": bool(a.get("hecho")),
                   "c": _color_reloj(a.get("color")),
                   "p": [[_texto_reloj(p["titulo"]), _texto_reloj(p["texto"])] for p in a.get("pasos", [])]}
            dias.append(dia)
            rapida.append([f, dia["ti"], km, dia["c"], dia["h"]])
            n += 1
        ficheros[f"sem{s}.json"] = {"lunes": (lunes + timedelta(days=7 * s)).isoformat(), "dias": dias}
    ficheros["hoy.json"] = {"l": lunes.isoformat(), "d": rapida}

    pp = datos.get("planPestana") or {}
    r = datos.get("resumen")
    puntos = lambda L: [[_texto_reloj(x.get("titulo")), _texto_reloj(x.get("texto"))] for x in L or []]
    res = {"f": r.get("fecha", ""), "ti": _texto_reloj(r.get("titulo")), "c": _color_reloj(r.get("color")),
           "fr": [_texto_reloj(x) for x in r.get("frases", [])],
           "kpi": [[_texto_reloj(k.get("valor")), _texto_reloj(k.get("texto"))] for k in r.get("kpi", [])],
           "pr": puntos(r.get("prioridades")), "vi": puntos(r.get("vigilar"))} if r else None
    sem = next((c for c in pp.get("cumplimiento", []) if c.get("lunes") == lunes.isoformat()), None)
    sa = pp.get("semanaActual") or {}
    semana = {"n": sa.get("n") or (sem or {}).get("n") or 0, "fa": _texto_reloj(sa.get("fase") or (sem or {}).get("fase")),
              "ak": _num_reloj((sem or {}).get("ak") or 0), "pk": _num_reloj((sem or {}).get("pk") or sa.get("km") or 0, 0),
              "pct": (sem or {}).get("pct") or 0}
    carreras = [{"f": c["fecha"], "n": _texto_reloj(c["nombre"]), "d": _texto_reloj(c.get("distancia")),
                 "pv": bool(c.get("provisional"))} for c in pp.get("proximas", [])]
    sal = datos.get("salud") or {}
    rec, pas = sal.get("recuperacion") or {}, sal.get("pasos") or {}
    fo = datos.get("forma") or {}
    vo2, pred = fo.get("vo2") or {}, fo.get("pred") or {}
    forma = {
        "rec": {"ti": _texto_reloj(rec.get("titulo")), "tx": _texto_reloj(rec.get("texto")),
                "c": _color_reloj(rec.get("estado"))} if rec else None,
        "pasos": {"p": pas.get("pasos") or 0, "o": pas.get("objetivo") or 0, "pct": pas.get("pct") or 0,
                  "f": pas.get("fecha", "")} if pas else None,
        "sueno": [[x["fecha"], _num_reloj(x.get("sueno_h")), x.get("sueno_pts") or 0]
                  for x in (fo.get("salud30") or [])[-7:] if x.get("sueno_h") is not None],
        "vo2": _num_reloj(vo2.get("valor"), 0) if vo2.get("valor") else None,
        "pred": [[_texto_reloj(x["nombre"]), _tiempo_reloj(x.get("t"))] for x in pred.get("filas", []) if x.get("t")],
    }
    gen = datos.get("generado", "")
    ficheros["reloj.json"] = {"v": VERSION, "gen": f"{gen[8:10]}/{gen[5:7]} {gen[11:16]}", "l": lunes.isoformat(),
                              "res": res, "sem": semana, "car": carreras, "forma": forma}
    return {nombre: _sin_nulos(contenido) for nombre, contenido in ficheros.items()}, n


def _sin_nulos(o):
    """Quita las claves con None: la app comprueba si una clave está en lugar de tratar nulos."""
    if isinstance(o, dict):
        return {k: _sin_nulos(v) for k, v in o.items() if v is not None}
    if isinstance(o, list):
        return [_sin_nulos(v) for v in o]
    return o
