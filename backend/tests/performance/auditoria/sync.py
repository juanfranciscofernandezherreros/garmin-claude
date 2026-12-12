"""La sincronización con un Garmin falso (spec 0096, T027–T029). Nunca llega a Garmin.

Ejecuta los mismos programas que el usuario (garmin_sync.main y garmin_details.main) contra la base desechable, con
el módulo «garminconnect» sustituido entero antes de importarlos y la red externa bloqueada por el vigilante.
  representativo  con las pausas del producto y una latencia INVENTADA por llamada: dice dónde se va el tiempo, no
                  cuánto tarda Garmin de verdad
  acelerado       sin pausas ni latencia: solo el trabajo propio (cálculo y base)
"""
import contextlib
import importlib
import io
import logging
import os
import sys
import time
import types
from datetime import date, timedelta

from . import aislamiento, medidas

LATENCIA = 0.15  # segundos por llamada en el perfil representativo (un supuesto, no una medida)
ACTIVIDADES = 30
TABLAS = ("actividades", "diario", "metricas", "pesos", "cargas")

dormir = time.sleep  # el de verdad, aunque luego se sustituya


def actividad(ident, dias):
    dia = (date.today() - timedelta(days=dias)).isoformat()
    return {"activityId": ident, "activityName": f"Inventada {ident}", "startTimeLocal": f"{dia} 10:00:00",
            "activityType": {"typeKey": "strength_training" if ident % 5 == 0 else "running"},
            "distance": 5000.0 + ident, "duration": 1500.0}


class GarminFalso:
    """Solo contesta lecturas. El estado es de clase porque el programa crea el cliente él mismo."""

    @classmethod
    def reiniciar(cls, actividades=(), latencia=0.0):
        cls.actividades, cls.latencia = list(actividades), latencia
        cls.fallan, cls.caducan, cls.llamadas, cls.esperado = set(), set(), [], 0.0

    def login(self, ruta):
        self._llamar("login")

    def _llamar(self, nombre):
        type(self).llamadas.append(nombre)
        if self.latencia:
            antes = time.perf_counter()
            dormir(self.latencia)
            type(self).esperado += time.perf_counter() - antes

    def __getattr__(self, nombre):
        if not nombre.startswith("get_"):
            raise AssertionError(f"la sincronización no debe llamar a {nombre}: solo lee")

        def responder(*args, **kwargs):
            self._llamar(nombre)
            if nombre in self.caducan:
                raise TimeoutError("tiempo agotado inventado")
            if nombre in self.fallan:
                raise RuntimeError("fallo inventado")
            if nombre == "get_activities_by_date":
                return [dict(a) for a in self.actividades if args[0] <= a["startTimeLocal"][:10] <= args[1]]
            if nombre == "get_device_last_used":
                return {"userProfileNumber": 1}
            if nombre in ("get_gear", "get_race_predictions", "get_devices"):
                return []
            return {}
        return responder


class Banco:
    """Los dos programas de sincronización listos para ejecutarse contra la instancia. Se usa con `with`."""

    def __init__(self, instancia, pausas):
        self.instancia, self.pausas = instancia, pausas
        self.dormido = 0.0

    def __enter__(self):
        self.pila = contextlib.ExitStack()
        self.pila.__enter__()
        try:
            self.pila.enter_context(self.instancia.activa())
            tokens = self.instancia.carpeta / "tokens"
            tokens.mkdir(exist_ok=True)
            nada = logging.NullHandler()  # con un manejador puesto, basicConfig no escribe en sync.log
            logging.getLogger().addHandler(nada)
            self.pila.callback(logging.getLogger().removeHandler, nada)
            nivel = logging.getLogger("sync").level
            logging.getLogger("sync").setLevel(logging.CRITICAL)
            self.pila.callback(logging.getLogger("sync").setLevel, nivel)
            falso = types.ModuleType("garminconnect")
            falso.Garmin = GarminFalso
            anterior = sys.modules.get("garminconnect")
            sys.modules["garminconnect"] = falso
            self.pila.callback(lambda: sys.modules.pop("garminconnect", None) if anterior is None
                               else sys.modules.__setitem__("garminconnect", anterior))
            antes = os.environ.get("GARMINTOKENS")
            os.environ["GARMINTOKENS"] = str(tokens)
            self.pila.callback(lambda: os.environ.pop("GARMINTOKENS", None) if antes is None
                               else os.environ.__setitem__("GARMINTOKENS", antes))
            original = time.sleep
            time.sleep = self._dormir
            self.pila.callback(setattr, time, "sleep", original)
            programas = []
            for nombre in ("app.cli.garmin_sync", "app.cli.garmin_details"):
                sys.modules.pop(nombre, None)  # la ruta de los tokens se decide al importar
                programas.append(importlib.import_module(nombre))
            self.sync, self.detalles = programas
            if self.sync.TOKENS != tokens:
                raise aislamiento.SinAislamiento("la sincronización no usa los tokens inventados")
        except BaseException:
            self.pila.__exit__(*sys.exc_info())
            raise
        return self

    def __exit__(self, *error):
        return self.pila.__exit__(*error)

    def _dormir(self, segundos):
        """La pausa del producto: en el representativo se cumple y se suma; en el acelerado solo se suma."""
        self.dormido += segundos
        if self.pausas:
            dormir(segundos)

    def sql(self, consulta, **p):
        con = self.instancia.conectar()
        try:
            return con.run(consulta, **p)
        finally:
            con.close()

    def vaciar(self):
        for tabla in TABLAS:
            self.sql(f"DELETE FROM garmin.{tabla}")

    def ejecutar(self, programa, *argumentos):
        salida = io.StringIO()
        anterior = sys.argv
        sys.argv = ["auditoria", *argumentos]
        try:
            with contextlib.redirect_stdout(salida):
                programa.main()
        finally:
            sys.argv = anterior
        return salida.getvalue()

    def completa(self):
        """Lo que hace el botón de sincronizar: los dos programas seguidos. Devuelve los tiempos."""
        self.dormido, GarminFalso.esperado, GarminFalso.llamadas = 0.0, 0.0, []
        t0 = time.perf_counter()
        self.ejecutar(self.sync)
        t1 = time.perf_counter()
        self.ejecutar(self.detalles)
        t2 = time.perf_counter()
        total, pausas = (t2 - t0) * 1000, self.dormido * 1000 if self.pausas else 0.0
        latencia = GarminFalso.esperado * 1000
        return {"total": total, "garmin_sync": (t1 - t0) * 1000, "garmin_details": (t2 - t1) * 1000,
                "pausas_del_producto": pausas, "latencia_simulada": latencia,
                "trabajo_propio": max(0.0, total - pausas - latencia),
                "llamadas": len(GarminFalso.llamadas), "pausas_pedidas": self.dormido * 1000}

    def filas(self):
        return {t: self.sql(f"SELECT count(*) FROM garmin.{t}")[0][0] for t in ("actividades", "diario")}


def lista_inicial():
    return [actividad(i, i * 2 + 1) for i in range(1, ACTIVIDADES + 1)]


def preparar(banco, caso, latencia):
    """Deja la base y el Garmin falso como pide el caso, sin cronometrar y sin esperas."""
    pausas, banco.pausas = banco.pausas, False
    try:
        GarminFalso.reiniciar(lista_inicial())
        banco.vaciar()
        if caso != "primera":
            banco.completa()
    finally:
        banco.pausas = pausas
    GarminFalso.latencia = latencia
    if caso == "incremental":
        GarminFalso.actividades = [actividad(1001, 0), actividad(1002, 0), *lista_inicial()]


def medir_caso(banco, caso, latencia, n):
    muestras, estado = {}, None
    for _ in range(n):
        preparar(banco, caso, latencia)
        for clave, valor in banco.completa().items():
            muestras.setdefault(clave, []).append(valor)
        estado = banco.filas()
    return muestras, estado


def ejecutar(o):
    veces = {"representativo": {"primera": 1, "incremental": 3, "repeticion": 3},
             "acelerado": {"primera": 5, "incremental": 5, "repeticion": 5}}
    ejecucion = medidas.Ejecucion("sync", latencia_simulada_s=LATENCIA, actividades_inventadas=ACTIVIDADES)
    with aislamiento.Instancia() as instancia:
        for perfil, casos in veces.items():
            representativo = perfil == "representativo"
            with Banco(instancia, pausas=representativo) as banco:
                for caso, n in casos.items():
                    n = min(n, o.repeticiones or n)
                    muestras, estado = medir_caso(banco, caso, LATENCIA if representativo else 0.0, n)
                    metricas = {k: medidas.resumir(v, "llamadas" if k == "llamadas" else "ms")
                                for k, v in muestras.items()}
                    ejecucion.escenario(f"sync.{perfil}.{caso}", metricas, filas_al_terminar=estado,
                                        pausas_cumplidas=representativo)
                    p = lambda k: medidas.percentil(muestras[k], 50) / 1000
                    print(f"  sync.{perfil}.{caso}: total {p('total'):.1f} s, pausas {p('pausas_del_producto'):.1f} s, "
                          f"latencia simulada {p('latencia_simulada'):.1f} s, propio {p('trabajo_propio'):.1f} s, "
                          f"{muestras['llamadas'][-1]} llamadas (n={n})", flush=True)
    return {"sync.json": ejecucion}
