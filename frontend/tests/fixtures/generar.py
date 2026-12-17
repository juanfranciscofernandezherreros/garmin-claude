r"""Fixtures del frontend React (spec 0093, T003). DATOS INVENTADOS: sin base, sin Garmin, sin .env y sin red.

Cada fichero es la respuesta de la API v1 de verdad (app.main.crear_app) con repositorios en memoria y los datos
inventados de las pruebas del backend, con una fecha fija para que salga siempre lo mismo. No se editan a mano.

  .\.venv\Scripts\python.exe frontend\tests\fixtures\generar.py     reescribe los .json de esta carpeta
"""
import json
import logging
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
for _ruta in (str(RAIZ), str(RAIZ / "backend")):
    if _ruta not in sys.path:
        sys.path.insert(0, _ruta)
sys.dont_write_bytecode = True

from app.domain.calculations.resumen import coach  # noqa: E402
from app.domain.errors import ErrorDashboard, PlanError  # noqa: E402
from app.main import crear_app  # noqa: E402
from app.repositories import connection  # noqa: E402
from app.schemas.dashboard import DashboardResponse, SincronizacionResumen  # noqa: E402
from app.services import dashboard_cache, dashboard_service  # noqa: E402
from app.services.sync_launcher import Sincronizador  # noqa: E402
from backend.tests.contract.test_dashboard import Memoria, MemoriaPeso, llamar  # noqa: E402
from backend.tests.contract.test_plan_sync import VERSION_VIEJA, RepoMemoria, ServicioPlan  # noqa: E402
from backend.tests.integration import entradas_sinteticas  # noqa: E402
from backend.tests.unit.test_dashboard_service import Datos, Plan  # noqa: E402

AVISO = "Datos inventados (spec 0093). Se genera con frontend/tests/fixtures/generar.py: no editar a mano."
HOY = date(2026, 12, 8)
ZONA = timezone(timedelta(hours=1))
VARIANTES = {"completo": "completa", "minimo": "escasa"}  # carpeta -> variante de las pruebas del backend


class Reloj(datetime):
    """La hora fija. astimezone() no cambia nada: el resultado no depende de la zona del ordenador."""

    @classmethod
    def now(cls, tz=None):
        return cls(HOY.year, HOY.month, HOY.day, 10, 30, tzinfo=ZONA)

    def astimezone(self, tz=None):
        return self


def _entradas(variante):
    """(D, X, PL, plan sin resolver) de las pruebas del backend, movidos a HOY."""
    leido = []

    def plan_apuntado(plan):
        leido.append(plan)
        return Plan(plan)

    with mock.patch.object(entradas_sinteticas, "HOY", HOY), mock.patch.object(entradas_sinteticas, "datetime", Reloj), \
            mock.patch.object(entradas_sinteticas, "Plan", plan_apuntado), \
            mock.patch.object(dashboard_service, "coach", lambda *a, **k: coach(*a, today=HOY, **k)):
        D, X, PL = entradas_sinteticas.entradas(variante)
    return D, X, PL, leido[0]


def _bascula():
    return {(HOY - timedelta(days=20)).isoformat(): {"peso": 71.2, "imc": 23.4, "grasa": 20.0, "basal": 1600},
            (HOY - timedelta(days=6)).isoformat(): {"peso": 70.4, "imc": 23.1, "grasa": 20.5}}


def _repositorios(variante):
    notas, comidas, peso = Memoria(("fecha", "texto")), Memoria(("fecha", "momento", "texto")), MemoriaPeso()
    if variante == "completa":
        ayer = (HOY - timedelta(days=1)).isoformat()
        notas.crear(HOY.isoformat(), "Primera nota inventada para las pruebas.")
        notas.crear(ayer, "Segunda nota inventada, de ayer.\nCon dos líneas y <b>marcas</b> que no son HTML.")
        comidas.crear(HOY.isoformat(), 1, "Desayuno inventado")
        comidas.crear(ayer, 3, "Comida inventada")
        for fecha, valores in _bascula().items():
            peso.poner_bascula(fecha, valores)
    return notas, comidas, peso


def _app(variante):
    D, X, PL, plan = _entradas(variante)
    notas, comidas, peso = _repositorios(variante)
    PL["bascula"] = peso.listar_bascula()
    datos = DashboardResponse(
        version=dashboard_service.VERSION, generated_at=Reloj.now().isoformat(timespec="seconds"), data=D, details=X,
        plan=PL, sync=SincronizacionResumen(ultima=PL["sync"], estado="disponible" if PL["sync"] else "desconocido"),
        capabilities=dict(dashboard_service.CAPACIDADES))
    repo_plan = RepoMemoria()
    repo_plan.plan = {**repo_plan.plan, **plan}
    falsa = Sincronizador(lambda script, segundos: (0, "Sync OK (7 días): datos inventados", ""))
    app = crear_app(dashboard=lambda: datos, notas=notas, comidas=comidas, peso=peso, plan=ServicioPlan(repo_plan),
                    sincronizar=falsa)
    return app, D


def _pedir(app, metodo, ruta, cuerpo=None, **cabeceras):
    estado, _, contenido = llamar(app, metodo, "/api/v1/" + ruta, cuerpo, **cabeceras)
    return {"_aviso": AVISO, "estado": estado, "cuerpo": contenido}


def _comparables(app, filas):
    """Los primeros pares de actividades que sí y que no se pueden comparar, según la API."""
    casos = {}
    for a in filas:
        for b in filas:
            if a["activityId"] == b["activityId"]:
                continue
            r = _pedir(app, "GET", f"comparacion?a={a['activityId']}&b={b['activityId']}")
            casos.setdefault("comparacion" if r["cuerpo"]["comparable"] else "comparacion-no-comparable", r)
            if len(casos) == 2:
                return casos
    raise AssertionError("los datos inventados no dan un par comparable y otro que no")


def _errores():
    """Cada error que la página tiene que distinguir (FR-006), tal como lo responde la API."""
    def sin_actividades():
        return dashboard_service.respuesta(datos=Datos({"actividades": []}), plan=Plan({}))

    def base_caida():
        raise PlanError("no se puede conectar con la base local (ConnectionRefusedError)")

    def plan_con_errores():
        # Spec 0106: sin actividades ya no es un error (estado_datos «sin_datos»); «sin_datos» sigue para un plan roto
        raise ErrorDashboard("El plan tiene errores de formato. Corrígelos con backend\\app\\cli\\plan.py y vuelve a intentarlo.")

    def interno():
        raise RuntimeError("fallo inventado")

    notas = Memoria(("fecha", "texto"))
    caducada = Sincronizador(lambda script, segundos: (1, "", "401 unauthorized"))
    app = crear_app(dashboard=sin_actividades, notas=notas, plan=ServicioPlan(RepoMemoria()), sincronizar=caducada)
    casos = {
        # La API de verdad mira primero la huella de la base: con la base caída responde «sin_base» (spec 0090)
        "base_no_disponible": _pedir(crear_app(dashboard=sin_actividades, huella=base_caida), "GET", "dashboard"),
        "sin_datos": _pedir(crear_app(dashboard=plan_con_errores, huella=None), "GET", "dashboard"),
        "validacion": _pedir(app, "POST", "notas", {"texto": "a"}),
        "regla": _pedir(app, "POST", "notas", {"fecha": HOY.isoformat(), "texto": " "}),
        "no_existe": _pedir(app, "DELETE", "notas/99"),
        "conflicto": _pedir(app, "PATCH", "plan", {"seccion": "dias", "clave": HOY.isoformat(),
                                                   "datos": {"t": "e", "label": "Inventado", "km": 5, "w": 0},
                                                   "expected_version": VERSION_VIEJA}),
        "origen_no_permitido": _pedir(app, "GET", "health", origin="http://otro.example"),
        "sincronizacion_fallida": _pedir(app, "POST", "sync"),
        "interno": _pedir(crear_app(dashboard=interno), "GET", "dashboard"),
    }
    return {"_aviso": AVISO, "casos": {k: {"estado": v["estado"], "cuerpo": v["cuerpo"]} for k, v in casos.items()}}


def generar():
    """{ruta relativa: contenido} de todos los fixtures. No escribe nada."""
    def sin_base_real():
        raise AssertionError("los fixtures no pueden abrir la base")

    salida = {}
    nivel = logging.root.manager.disable
    logging.disable(logging.CRITICAL)  # los errores provocados no tienen que verse
    try:
        with mock.patch.object(connection, "conectar", sin_base_real), \
                mock.patch.object(dashboard_cache, "datetime", Reloj):
            for carpeta, variante in VARIANTES.items():
                app, filas = _app(variante)
                rutas = ["dashboard", "estado", "vistas", "notas", "comidas", "peso", "bascula"]
                if variante == "completa":
                    rutas += ["health", "plan"]
                for ruta in rutas:
                    salida[f"{carpeta}/{ruta}.json"] = _pedir(app, "GET", ruta)
                # La ficha de cada actividad se pide al abrirla (spec 0096, P33): {id: respuesta} de las que tienen ficha
                fichas = {}
                for fila in salida[f"{carpeta}/vistas.json"]["cuerpo"]["views"]["actividad"]["lista"]:
                    r = _pedir(app, "GET", f"vistas/actividad/{fila['id']}")
                    if r["estado"] == 200:
                        fichas[str(fila["id"])] = r["cuerpo"]
                salida[f"{carpeta}/fichas.json"] = {"_aviso": AVISO, "estado": 200, "cuerpo": {"fichas": fichas}}
                if variante == "completa":
                    for nombre, caso in _comparables(app, filas).items():
                        salida[f"{carpeta}/{nombre}.json"] = caso
                    salida[f"{carpeta}/sync.json"] = _pedir(app, "POST", "sync")
            salida["errores.json"] = _errores()
    finally:
        logging.disable(nivel)
    return salida


def texto(contenido):
    return json.dumps(contenido, ensure_ascii=False, indent=1) + "\n"


def main():
    for ruta, contenido in generar().items():
        destino = CARPETA / ruta
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(texto(contenido), encoding="utf-8", newline="\n")
        print(f"{ruta}: {destino.stat().st_size} bytes")


if __name__ == "__main__":
    main()
