"""Cómo crece todo con el número de actividades (spec 0096, T025 y T026): 100, 500, 2500, 5000 y 20000.

El mismo método en todos los tamaños: la base se vacía y se carga (con ANALYZE) fuera del cronómetro, la API es un
proceso nuevo y la web se mide conectada (Hoy y Actividad, escritorio). Lo que no se puede ejecutar queda anotado
como límite, con su motivo: nunca se baja el volumen sin decirlo.
"""
import gc
import json
import time
import uuid

from app.config.settings import PUERTO_API, PUERTO_FRONTEND

from . import aislamiento, arranque, fixtures, medidas, sql, web
from .api import Asgi, Http, con_claves, cronometrar, dashboard_de, get
from .servicios import Servicios, pedir

# Muestras de lo lento (reconstruir) y de lo rápido (acierto de caché) según el tamaño
MUESTRAS = {100: (5, 30), 500: (5, 30), 2500: (5, 20), 5000: (3, 20), 20000: (2, 10)}
# Bytes por actividad que puede llegar a pedir el servidor (pico de RSS). Medido el 2026-12-12 (spec 0096, T192) con
# datos sintéticos: 280 000 con 2500 actividades y 260 000 con 5000 (pendiente 239 000 sobre una base de 103 MB).
# 300 000 deja un margen de ≈7 % sobre lo máximo observado; la guarda del 80 % de la memoria libre no se toca.
MEMORIA_POR_ACTIVIDAD = 300_000
LIMITE_WEB_MS = 180_000


def cabe(n, libre):
    """None si hay memoria para intentarlo; si no, el motivo."""
    pide = n * MEMORIA_POR_ACTIVIDAD
    if libre is not None and pide > libre * 0.8:
        return f"podría pedir {pide / 1e9:.1f} GB y solo hay {libre / 1e9:.1f} GB libres"
    return None


def api_de(instancia, ejecucion, conjunto, lentas, rapidas):
    n = conjunto["n"]
    carreras = [a["id"] for a in conjunto["actividades"] if a["datos"]["activityType"]["typeKey"] == "running"][-2:]
    with Servicios(instancia.entorno(), limite=600) as s:
        cliente = Http(s)
        medir = lambda nombre, peticion, valido, veces, calienta=0: cronometrar(
            cliente, ejecucion, nombre, peticion, valido, veces, calienta, actividades=n)
        medir("dashboard.frio", get("/dashboard"), dashboard_de(n), 1)
        medir("dashboard.fresco", get("/dashboard?fresco=true"), dashboard_de(n), lentas)
        medir("dashboard.caliente", get("/dashboard"), dashboard_de(n), rapidas, 1)
        marca = cliente("GET", "/dashboard")[1]["etag"]
        medir("dashboard.304", get("/dashboard", {"If-None-Match": marca}),
              lambda e, _, c: e == 304 and not c, rapidas)
        medir("vistas.primera", get("/vistas"), con_claves("views", "today"), 1)
        medir("vistas.caliente", get("/vistas"), con_claves("views", "today"), rapidas)
        medir("comparacion", get(f"/comparacion?a={carreras[0]}&b={carreras[1]}"), con_claves("resumen"), rapidas)


def sql_de(instancia, ejecucion, n):
    with instancia.activa():
        api = Asgi()
        try:
            with sql.anotar() as r:
                estado = api("GET", "/dashboard?fresco=true")[0]
        finally:
            api.cerrar()
    if estado != 200:
        raise RuntimeError(f"el dashboard responde {estado}")
    ejecucion.escenario(f"escala.{n}.sql.dashboard", {
        "conexiones": {"unidad": "conexiones", "valor": len(r.conexiones)},
        "consultas": {"unidad": "consultas", "valor": len(r.consultas)},
        "filas": {"unidad": "filas", "valor": sum(q["filas"] for q in r.consultas)},
        "volumen_aproximado": {"unidad": "bytes", "valor": sum(q["bytes"] for q in r.consultas)},
        "consultas_ida_y_vuelta": medidas.resumir([sum(q["ms"] for q in r.consultas)], "ms")}, actividades=n)


def web_de(instancia, ejecucion, conjunto, dist, muestras):
    n = conjunto["n"]
    with Servicios(instancia.entorno(), dist=dist, puerto_api=PUERTO_API, puerto_web=PUERTO_FRONTEND, limite=600) as s:
        marca = f"marca-auditoria-{uuid.uuid4().hex}"
        if pedir(s.url("/notas"), "POST", {"fecha": conjunto["notas"][0]["fecha"], "texto": marca})[0] != 200:
            raise aislamiento.SinAislamiento("no se ha podido marcar la instancia")
        datos = web.correr({**instancia.entorno(), "AUDITORIA_MARCA": marca}, instancia.carpeta, "conectado",
                           "--muestras", str(muestras), "--pestanas", "hoy,actividad", "--vistas", "escritorio",
                           "--temas", "light", "--limite", str(LIMITE_WEB_MS))
    antes = len(ejecucion.datos["escenarios"])
    web.anotar(ejecucion, datos, actividades=n)
    for e in ejecucion.datos["escenarios"][antes:]:
        e["scenario_id"] = f"escala.{n}.{e['scenario_id']}"


def ejecutar(o):
    arranque.comprobar_puertos()
    solo = getattr(o, "escala_tamano", None)
    tamanos = [solo] if solo else list(fixtures.TAMANOS)
    ejecucion = medidas.Ejecucion("escala", semilla=o.semilla, tamanos=tamanos)
    ejecucion.datos["tamanos"] = {}
    with aislamiento.Instancia() as instancia:
        dist = instancia.carpeta / "web"
        arranque.montar(instancia.entorno(), dist, False)
        for n in tamanos:
            lentas, rapidas = MUESTRAS[n]
            if o.repeticiones:
                lentas, rapidas = min(lentas, o.repeticiones), min(rapidas, o.repeticiones)
            ficha = ejecucion.datos["tamanos"][str(n)] = {"limites": []}
            motivo = cabe(n, (medidas.memoria_libre() or {}).get("libre"))
            if motivo:
                ficha["limites"].append(f"no ejecutado: {motivo}")
                print(f"  escala.{n}: no ejecutado ({motivo})", flush=True)
                continue
            t0 = time.perf_counter()
            conjunto = fixtures.generar(n, o.semilla)
            ficha["datos"] = fixtures.manifiesto(conjunto)
            fixtures.cargar(instancia, conjunto)
            for a in conjunto["actividades"]:
                a["detalle"] = None  # ya está en la base: no ocupa memoria mientras se mide
            gc.collect()
            ficha["preparacion_s"] = round(time.perf_counter() - t0, 1)
            print(f"== {n} actividades (preparado en {ficha['preparacion_s']} s)", flush=True)
            antes = len(ejecucion.datos["escenarios"])
            for que, paso in (("api", lambda: api_de(instancia, ejecucion, conjunto, lentas, rapidas)),
                              ("sql", lambda: sql_de(instancia, ejecucion, n)),
                              ("web", lambda: web_de(instancia, ejecucion, conjunto, dist, min(lentas, 3)))):
                try:
                    paso()
                except aislamiento.SinAislamiento:
                    raise
                except Exception as e:  # noqa: BLE001 — un límite se anota y se sigue con lo demás
                    ficha["limites"].append(f"{que}: {medidas.categoria(e)}")
                    print(f"  escala.{n}.{que}: LÍMITE ({medidas.categoria(e)})", flush=True)
            for e in ejecucion.datos["escenarios"][antes:]:
                if e["scenario_id"].startswith("api.http."):
                    e["scenario_id"] = f"escala.{n}.api.{e['scenario_id'][len('api.http.'):]}"
    return {"escala.json": ejecucion}
