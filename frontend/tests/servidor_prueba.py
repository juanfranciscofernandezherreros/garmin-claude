"""Servidores de la regresión del dashboard (spec 0089, T023). DATOS INVENTADOS: sin base, sin Garmin y sin .env.

- 127.0.0.1:5182  la API v1 de verdad, con repositorios en memoria.
- 127.0.0.1:5180  el frontend conectado; en /sin-api/ la misma página apuntando a una API que no existe.
- 127.0.0.1:5181  la página con los datos dentro (la web anterior, ensamblar.pagina), con los mismos datos: la referencia.

Lo lanza dashboard-regression.js. Escribe una línea JSON cuando está listo y se cierra al cerrarse su entrada.
"""
import json
import os
import sys
import tempfile
import threading
import time
from datetime import date, timedelta
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]
sys.dont_write_bytecode = True

import uvicorn  # noqa: E402

import comprobar  # noqa: E402
from app.cli import generar_dashboard  # noqa: E402
from app.config import settings  # noqa: E402
from app.main import crear_app  # noqa: E402
from app.services import dashboard_service  # noqa: E402
from app.services.sync_launcher import Sincronizador  # noqa: E402
from backend.tests.contract.test_dashboard import Memoria  # noqa: E402
from backend.tests.golden import referencia  # noqa: E402
from backend.tests.unit.test_dashboard_service import Plan, dependencias  # noqa: E402
from frontend import ensamblar, serve  # noqa: E402

HOY = date(2026, 12, 8)  # el día que la regresión le dice al navegador que es
PUERTO_SIN_API = 5199
# Otro primer puerto si el dashboard del usuario está abierto: frontend, referencia y API
BASE = int(os.environ.get("GARMIN_PRUEBA_BASE") or settings.PUERTO_FRONTEND)
WEB, REFERENCIA, API = BASE, BASE + 1, BASE + 2


def plan():
    p = referencia.plan_sintetico()
    lunes = HOY - timedelta(days=HOY.weekday() + 7)
    for i, semana in enumerate(p["semanas"]):
        semana["lunes"] = (lunes + timedelta(days=7 * i)).isoformat()
    for carrera in p["carreras"]:
        carrera.update(nombre="Media de prueba", fecha="2027-04-04")
    p["textos"]["articulos"] = [{
        "id": "prueba", "titulo": "Artículo inventado para la regresión", "fecha": HOY.isoformat(),
        "resumen": "Texto de relleno que solo sirve para comprobar que la pestaña se pinta igual.",
        "bloques": [{"t": "parrafo", "texto": "Párrafo inventado."}]}]
    return p


def apuntes():
    notas, comidas = Memoria(("fecha", "texto")), Memoria(("fecha", "momento", "texto"))
    notas.crear(HOY.isoformat(), "Primera nota inventada para la regresión del dashboard.")
    notas.crear((HOY - timedelta(days=1)).isoformat(), "Segunda nota inventada, de ayer.")
    comidas.crear(HOY.isoformat(), 1, "Desayuno inventado")
    comidas.crear((HOY - timedelta(days=1)).isoformat(), 3, "Comida inventada")
    return notas, comidas


def con_apuntes(html, notas, comidas):
    """La página con datos dentro no pide notas ni comidas (necesitan el programa): aquí se le dan las inventadas."""
    datos = lambda repo: json.dumps(repo.listar(), ensure_ascii=False).replace("</", "<\\/")
    guion = f"<script>notasApi=async()=>({datos(notas)});comidasApi=async()=>({datos(comidas)});</script>"
    antes, cierre, despues = html.rpartition("</body>")
    return antes + guion + cierre + despues


def pagina_clasica(datos):
    """La página anterior con los datos dentro; el generador monta ya la de React (spec 0093)."""
    return ensamblar.pagina({**datos, "V": generar_dashboard.vistas_pagina(datos)})


class Callado(serve.NoCache):
    def log_message(self, *_):
        pass


def servir(puerto, manejador, carpeta):
    s = serve.Servidor(("127.0.0.1", puerto), partial(manejador, directory=str(carpeta)))
    threading.Thread(target=s.serve_forever, daemon=True).start()


def main():
    carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-reg-"))
    deps = dependencias(plan=Plan(plan()))
    # Una predicción más antigua: sin dos fechas no hay gráfica de evolución en Forma
    predicciones = deps["datos"].bd["metricas"]["predicciones"]
    predicciones.insert(0, {**predicciones[0], "calendarDate": "2026-11-01"})
    filas, detalle, pl = dashboard_service.construir(**deps)
    notas, comidas = apuntes()
    (carpeta / "referencia").mkdir()
    (carpeta / "referencia" / "index.html").write_text(
        con_apuntes(pagina_clasica({"D": filas, "X": detalle, "PL": pl, "leido": "08/12/2026 10:00"}),
                    notas, comidas), encoding="utf-8")
    ensamblar.construir_dist(carpeta / "dist", origen_api=f"http://127.0.0.1:{API}")
    settings.ORIGENES_PERMITIDOS = frozenset({f"http://127.0.0.1:{WEB}"})  # solo en esta prueba
    ensamblar.construir_dist(carpeta / "dist" / "sin-api", origen_api=f"http://127.0.0.1:{PUERTO_SIN_API}")

    servir(WEB, Callado, carpeta / "dist")
    servir(REFERENCIA, Callado, carpeta / "referencia")
    # La sincronización es siempre falsa: la regresión pulsa el botón y no puede llegar a Garmin
    falsa = Sincronizador(lambda script, segundos: (0, "Sync OK (7 días): datos inventados", ""))
    app = crear_app(dashboard=lambda: dashboard_service.respuesta(**deps), notas=notas, comidas=comidas,
                    sincronizar=falsa, huella=lambda: 1)  # con marca: cambiar de pestaña recibe 304
    api = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=API, log_level="critical", access_log=False))
    hilo = threading.Thread(target=api.run, daemon=True)
    hilo.start()
    while not api.started:
        if not hilo.is_alive():
            sys.exit("la API de prueba no ha arrancado")
        time.sleep(0.05)
    print(json.dumps({"listo": True, "navegador": comprobar._buscar_navegador()}), flush=True)
    sys.stdin.read()
    api.should_exit = True
    hilo.join(5)


if __name__ == "__main__":
    main()
