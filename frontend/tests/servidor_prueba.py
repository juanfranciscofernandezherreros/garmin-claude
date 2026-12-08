"""Servidores de la regresión del dashboard (spec 0089, T023). DATOS INVENTADOS: sin base, sin Garmin y sin .env.

- 127.0.0.1:5182  la API v1 de verdad, con repositorios en memoria.
- 127.0.0.1:5180  el frontend conectado; en /sin-api/ la misma página apuntando a una API que no existe.
- 127.0.0.1:5181  la página de siempre (build_dashboard.pagina) con los mismos datos: la referencia.

Lo lanza dashboard-regression.js. Escribe una línea JSON cuando está listo y se cierra al cerrarse su entrada.
"""
import json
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

import build_dashboard  # noqa: E402
import comprobar  # noqa: E402
import serve  # noqa: E402
from app.main import crear_app  # noqa: E402
from app.services import dashboard_service  # noqa: E402
from app.services.sync_launcher import Sincronizador  # noqa: E402
from backend.tests.contract.test_dashboard import Memoria  # noqa: E402
from backend.tests.golden import referencia  # noqa: E402
from backend.tests.unit.test_dashboard_service import Plan, dependencias  # noqa: E402
from frontend import ensamblar  # noqa: E402

HOY = date(2026, 12, 8)  # el día que la regresión le dice al navegador que es
PUERTO_SIN_API = 5199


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


class Referencia(serve.NoCache):
    """La página de siempre, con las mismas notas y comidas en api/notas y api/comidas."""
    apuntes = {}

    def log_message(self, *_):
        pass

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta not in self.apuntes:
            return super().do_GET()
        cuerpo = json.dumps(self.apuntes[ruta].listar(), ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)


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
    build_dashboard.destino = lambda: "local"  # sin leer .env
    (carpeta / "referencia").mkdir()
    (carpeta / "referencia" / "index.html").write_text(
        build_dashboard.pagina({"D": filas, "X": detalle, "PL": pl, "leido": "08/12/2026 10:00"}), encoding="utf-8")
    ensamblar.construir_dist(carpeta / "dist")
    ensamblar.construir_dist(carpeta / "dist" / "sin-api", origen_api=f"http://127.0.0.1:{PUERTO_SIN_API}")

    notas, comidas = apuntes()
    Referencia.apuntes = {"/api/notas": notas, "/api/comidas": comidas}
    servir(5180, Callado, carpeta / "dist")
    servir(5181, Referencia, carpeta / "referencia")
    # La sincronización es siempre falsa: la regresión pulsa el botón y no puede llegar a Garmin
    falsa = Sincronizador(lambda script, segundos: (0, "Sync OK (7 días): datos inventados", ""))
    app = crear_app(dashboard=lambda: dashboard_service.respuesta(**deps), notas=notas, comidas=comidas,
                    sincronizar=falsa)
    api = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=5182, log_level="critical", access_log=False))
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
