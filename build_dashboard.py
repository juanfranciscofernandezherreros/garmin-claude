"""Genera dashboard.html con los datos y el plan de la base elegida en .env (Supabase o local, spec 0088), y los datos de las apps (APK y app nativa).

La plantilla de la página vive en frontend/src/ (spec 0089) y la monta frontend/ensamblar.py; el cálculo de los datos, en datos_dashboard.py (spec 0049).
notas_local.py usa las dos cosas para servir el dashboard al día sin generar nada.
"""
import json
import os
import sys
from pathlib import Path

from datos_dashboard import ErrorDatos, construir
from frontend import ensamblar
from plan_bd import destino

ROOT = Path(__file__).parent
UI = ROOT / "ui"

TEMPLATE = ensamblar.plantilla()


def js(o, **kw):
    return json.dumps(o, separators=(",", ":"), **kw).replace("</", "<\\/")


def pagina(datos):
    """El HTML completo del dashboard con estos datos (los de construir())."""
    html = TEMPLATE.replace("__ORIGEN__", "la base local" if destino() == "local" else "Supabase").replace("__BUILT__", datos["leido"]).replace("__NACT__", str(len(datos["D"]))) \
        .replace("__DATA__", js(datos["D"], ensure_ascii=False)).replace("__DET__", js(datos["X"])).replace("__PLAN__", js(datos["PL"], ensure_ascii=False))
    # Lógica compartida (ui/*.js) y diseño móvil: los mismos en la web, la APK y el frontend conectado
    return ensamblar.con_diseno_movil(ensamblar.con_logica(html))


# ----------------------------------------------------------------------------- app del reloj (spec 0059)

RELOJ = ROOT / "connectiq" / "resources" / "jsonData"
RELOJ_SEMANAS = 5          # semana actual y 4 más: una fichero por semana para no pasar de la memoria del reloj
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


def datos_reloj(datos, carpeta=RELOJ):
    """Escribe los datos de la app del reloj a partir de datos.json de la app nativa (misma lógica que el dashboard).

    hoy.json para la vista rápida, sem0…sem4.json con los días y sus pasos, y reloj.json con el Resumen, la semana,
    las carreras y la forma. Sin peso ni actividades. Devuelve el número de días exportados."""
    from datetime import date, timedelta
    hoy = date.fromisoformat(datos["hoy"])
    lunes = hoy - timedelta(days=hoy.weekday())
    carpeta.mkdir(parents=True, exist_ok=True)
    por_fecha = {a["fecha"]: a for a in datos.get("agenda", [])}
    rapida, n = [], 0
    for s in range(RELOJ_SEMANAS):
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
        _escribir_reloj(carpeta / f"sem{s}.json", {"lunes": (lunes + timedelta(days=7 * s)).isoformat(), "dias": dias})
    _escribir_reloj(carpeta / "hoy.json", {"l": lunes.isoformat(), "d": rapida})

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
    _escribir_reloj(carpeta / "reloj.json", {"v": 1, "gen": f"{gen[8:10]}/{gen[5:7]} {gen[11:16]}",
                                             "l": lunes.isoformat(), "res": res,
                                             "sem": semana, "car": carreras, "forma": forma})
    return n


def _sin_nulos(o):
    """Quita las claves con None: la app comprueba si una clave está en lugar de tratar nulos."""
    if isinstance(o, dict):
        return {k: _sin_nulos(v) for k, v in o.items() if v is not None}
    if isinstance(o, list):
        return [_sin_nulos(v) for v in o]
    return o


def _escribir_reloj(ruta, obj):
    from comprobar import RELOJ_MAX_BYTES  # mismo límite que vigila comprobar.py connectiq
    t = json.dumps(_sin_nulos(obj), ensure_ascii=False, separators=(",", ":"))
    ruta.write_text(t, encoding="utf-8")
    if len(t.encode("utf-8")) > RELOJ_MAX_BYTES:
        print(f"Aviso: {ruta.name} ocupa {len(t.encode('utf-8'))} bytes; puede no caber en la memoria del reloj")


def leer_datos():
    """Los datos del dashboard. Con GARMIN_LEGACY_DASHBOARD=0 los compone el backend nuevo (spec 0089)."""
    if os.environ.get("GARMIN_LEGACY_DASHBOARD") != "0":
        return construir()
    from datetime import datetime
    sys.path.insert(0, str(ROOT / "backend"))
    from app.domain.errors import ErrorDashboard
    from app.services import dashboard_service
    try:
        filas, detalle, pl = dashboard_service.construir()
    except ErrorDashboard as e:
        raise ErrorDatos(str(e)) from None
    return {"D": filas, "X": detalle, "PL": pl, "leido": datetime.now().strftime("%d/%m/%Y %H:%M")}


def main():
    from datetime import datetime
    try:
        datos = leer_datos()
    except ErrorDatos as e:
        sys.exit(str(e))
    rows, DET, PLAN = datos["D"], datos["X"], datos["PL"]
    html = pagina(datos)
    (ROOT / "dashboard.html").write_text(html, encoding="utf-8")
    print("dashboard.html generado:", len(rows), "actividades,", round(len(html) / 1024), "KB")
    # APK (spec 0032): el www de la app es este mismo HTML más cordova.js, así la web y la APK nunca se separan
    from comprobar import html_apk as _html_apk
    if (ROOT / "apk" / "config.xml").exists():
        (ROOT / "apk" / "www").mkdir(exist_ok=True)
        (ROOT / "apk" / "www" / "index.html").write_text(_html_apk(html), encoding="utf-8")
        print("apk/www/index.html actualizado (mismo dashboard + cordova.js)")
    # App nativa (spec 0033): los mismos datos y la misma lógica del plan (ui/plan.js), exportados con Node a datos.json
    if (ROOT / "android" / "app").exists():
        import shutil as _sh, subprocess as _sp, tempfile as _tf
        _node = _sh.which("node")
        if not _node:
            print("Aviso: sin Node no se exportan los datos de la app nativa (android/)")
        else:
            with _tf.TemporaryDirectory() as _d:
                _ent = Path(_d) / "entrada.json"
                _ent.write_text(json.dumps({"PL": PLAN, "D": rows, "X": DET, "generado": datetime.now().strftime("%Y-%m-%dT%H:%M"),
                                            "hoy": datetime.now().strftime("%Y-%m-%d")}, ensure_ascii=False), encoding="utf-8")
                _r = _sp.run([_node, str(UI / "exportar_app.js"), str(_ent),
                              str(ROOT / "android" / "app" / "src" / "main" / "assets" / "datos.json")],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
            print(_r.stdout.strip() or "Aviso: la exportación de la app nativa no ha dicho nada")
            if _r.returncode:
                print("Aviso: no se han exportado los datos de la app nativa:", _r.stderr.strip()[-300:])
            # App del reloj (spec 0059): un recorte de esos mismos datos, dentro de connectiq/ y fuera de git
            elif (ROOT / "connectiq" / "manifest.xml").exists():
                _app = json.loads((ROOT / "android" / "app" / "src" / "main" / "assets" / "datos.json").read_text(encoding="utf-8"))
                print("connectiq/resources/jsonData/ actualizado:", datos_reloj(_app), "días del plan para el reloj")

    # Comprobación automática del HTML generado (spec 0005) y, si pasa, en un navegador sin ventana (spec 0016):
    # si algo falla, sale con error para que «Actualizar dashboard.bat» se pare y lo enseñe.
    from comprobar import dashboard as _comprobar, navegador as _comprobar_navegador, servidor as _comprobar_servidor
    # Coherencia entre pestañas (spec 0063): se enseña, pero no impide tener el dashboard
    from comprobar import coherencia as _coherencia
    _coherencia(datos=PLAN)
    _codigo = _comprobar(ROOT / "dashboard.html")
    _codigo = _codigo or _comprobar_navegador(ROOT / "dashboard.html")
    # Defensas de api/sincronizar del programa local (spec 0058), con una sincronización falsa: no llama a Garmin
    sys.exit(_codigo or _comprobar_servidor())


if __name__ == "__main__":
    main()
