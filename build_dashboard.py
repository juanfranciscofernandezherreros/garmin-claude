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
from plan_bd import destino  # añade backend/ a la ruta
from app.integrations import snapshot_files
from app.services import snapshot_service, watch_snapshot

ROOT = Path(__file__).parent
UI = ROOT / "ui"

TEMPLATE = ensamblar.plantilla()


def js(o, **kw):
    return json.dumps(o, separators=(",", ":"), **kw).replace("</", "<\\/")


def vistas_pagina(datos):
    """Las vistas calculadas por el backend que la página solo pinta (spec 0089, T058)."""
    from datetime import datetime
    from app.services import vistas_service
    momento = datos.get("momento") or datetime.now()
    return vistas_service.para_pagina(vistas_service.componer(datos["D"], datos["X"], datos["PL"], momento)["views"])


def pagina(datos):
    """El HTML completo del dashboard con estos datos (los de construir())."""
    html = TEMPLATE.replace("__ORIGEN__", "la base local" if destino() == "local" else "Supabase").replace("__BUILT__", datos["leido"]).replace("__NACT__", str(len(datos["D"]))) \
        .replace("__VISTAS__", js(vistas_pagina(datos), ensure_ascii=False)) \
        .replace("__DATA__", js(datos["D"], ensure_ascii=False)).replace("__DET__", js(datos["X"])).replace("__PLAN__", js(datos["PL"], ensure_ascii=False))
    # Lógica compartida (ui/*.js) y diseño móvil: los mismos en la web, la APK y el frontend conectado
    return ensamblar.con_diseno_movil(ensamblar.con_logica(html))


# ----------------------------------------------------------------------------- app del reloj (spec 0059)

RELOJ = ROOT / "connectiq" / "resources" / "jsonData"
ASSETS_APP = ROOT / "android" / "app" / "src" / "main" / "assets" / "datos.json"


def datos_reloj(datos, carpeta=RELOJ):
    """Escribe los datos del reloj a partir de datos.json de la app nativa. Devuelve el número de días exportados."""
    from comprobar import RELOJ_MAX_BYTES  # mismo límite que vigila comprobar.py connectiq
    ficheros, n = watch_snapshot.reloj(datos)
    snapshot_files.escribir_reloj(ficheros, carpeta, RELOJ_MAX_BYTES)
    return n


def nuevo_camino():
    """Con GARMIN_LEGACY_DASHBOARD=0 los datos y las instantáneas los calcula el backend nuevo (spec 0089)."""
    return os.environ.get("GARMIN_LEGACY_DASHBOARD") == "0"


def exportar_app(filas, detalle, pl, momento):
    """datos.json de la app nativa. El camino de siempre lo calcula con Node (ui/exportar_app.js); el nuevo, con el
    backend, que da el mismo contenido. Devuelve si se ha escrito."""
    if nuevo_camino():
        datos = snapshot_service.offline(filas, detalle, pl, momento.strftime("%Y-%m-%dT%H:%M"),
                                         momento.strftime("%Y-%m-%d"))
        snapshot_files.escribir_app(datos, ASSETS_APP)
        print(f"datos.json de la app nativa: {len(datos['agenda'])} días del plan, {len(filas)} actividades")
        return True
    import shutil, subprocess, tempfile
    node = shutil.which("node")
    if not node:
        print("Aviso: sin Node no se exportan los datos de la app nativa (android/)")
        return False
    with tempfile.TemporaryDirectory() as d:
        entrada = Path(d) / "entrada.json"
        entrada.write_text(json.dumps({"PL": pl, "D": filas, "X": detalle, "generado": momento.strftime("%Y-%m-%dT%H:%M"),
                                       "hoy": momento.strftime("%Y-%m-%d")}, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([node, str(UI / "exportar_app.js"), str(entrada), str(ASSETS_APP)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.strip() or "Aviso: la exportación de la app nativa no ha dicho nada")
    if r.returncode:
        print("Aviso: no se han exportado los datos de la app nativa:", r.stderr.strip()[-300:])
        return False
    # Las cifras que la app solo pinta las calcula el backend por los dos caminos (spec 0089, T037)
    datos = json.loads(ASSETS_APP.read_text(encoding="utf-8"))
    snapshot_files.escribir_app(snapshot_service.completar(datos), ASSETS_APP)
    return True


def leer_datos():
    """Los datos del dashboard. Con GARMIN_LEGACY_DASHBOARD=0 los compone el backend nuevo (spec 0089)."""
    if not nuevo_camino():
        return construir()
    from datetime import datetime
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
    # App nativa (spec 0033): los mismos datos que el dashboard, ya calculados
    if (ROOT / "android" / "app").exists():
        escrito = exportar_app(rows, DET, PLAN, datetime.now())
        # App del reloj (spec 0059): un recorte de esos mismos datos, dentro de connectiq/ y fuera de git
        if escrito and (ROOT / "connectiq" / "manifest.xml").exists():
            _app = json.loads(ASSETS_APP.read_text(encoding="utf-8"))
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
