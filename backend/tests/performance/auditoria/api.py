"""Latencia y tamaño de cada operación de la API (spec 0096, T014 y T018), de dos maneras que no se mezclan:

  api.asgi.*  la aplicación dentro de este proceso: cálculo y serialización, sin red
  api.http.*  un uvicorn propio en 127.0.0.1: además el transporte; su CPU y memoria son las del servidor

Todas las respuestas se comprueban por su contenido, no solo por el estado. Las escrituras van a la base desechable.
"""
import asyncio
import json
import os
import threading
import time
from datetime import date, timedelta

from . import aislamiento, fixtures, medidas
from .servicios import Servicios, pedir

RAPIDAS, LENTAS, CALENTAMIENTO, ESCRITURAS = 50, 5, 3, 20


# ------------------------------------------------------------------ las dos maneras de pedir
class Asgi:
    modo = "asgi"

    def __init__(self):
        from app.main import crear_app
        self.app = crear_app()
        self.bucle = asyncio.new_event_loop()

    def __call__(self, metodo, ruta, cuerpo=None, cabeceras=None):
        """(estado, cabeceras en minúscula, bytes)."""
        datos = b"" if cuerpo is None else json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
        todas = {"host": "127.0.0.1:5182", "x-notas": "1", "content-type": "application/json",
                 "content-length": str(len(datos)), **{k.lower(): v for k, v in (cabeceras or {}).items()}}
        ruta, _, consulta = ("/api/v1" + ruta).partition("?")
        scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": metodo, "scheme": "http",
                 "path": ruta, "raw_path": ruta.encode(), "query_string": consulta.encode(), "root_path": "",
                 "headers": [(k.encode(), v.encode("utf-8")) for k, v in todas.items()],
                 "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 5182)}
        mensajes, enviado = [], False

        async def recibir():
            nonlocal enviado
            if not enviado:
                enviado = True
                return {"type": "http.request", "body": datos, "more_body": False}
            await asyncio.sleep(3600)

        async def enviar(m):
            mensajes.append(m)

        self.bucle.run_until_complete(self.app(scope, recibir, enviar))
        inicio = next(m for m in mensajes if m["type"] == "http.response.start")
        contenido = b"".join(m.get("body", b"") for m in mensajes if m["type"] == "http.response.body")
        return inicio["status"], {k.decode().lower(): v.decode() for k, v in inicio["headers"]}, contenido

    def cerrar(self):
        self.bucle.close()


class Http:
    modo = "http"

    def __init__(self, servicios):
        self.servicios = servicios

    def __call__(self, metodo, ruta, cuerpo=None, cabeceras=None):
        estado, cab, contenido = pedir(self.servicios.url(ruta), metodo, cuerpo, cabeceras)
        return estado, {k.lower(): v for k, v in cab.items()}, contenido


# ------------------------------------------------------------------ medir una operación
def cronometrar(cliente, ejecucion, nombre, peticion, valido, n, calentamiento=0, preparar=None, **condiciones):
    """peticion() -> (metodo, ruta, cuerpo, cabeceras). valido(estado, cabeceras, bytes) -> bool."""
    pared, cpu, tamanos, errores = [], [], [], {}
    pid = cliente.servicios.pid_api if cliente.modo == "http" else None
    cpu_servidor = 0.0
    for i in range(-calentamiento, n):
        if preparar:
            preparar()
        metodo, ruta, cuerpo, cabeceras = peticion()
        antes_servidor = medidas.cpu_de(pid) if pid else None
        antes_cpu, antes = time.process_time(), time.perf_counter()
        try:
            estado, cab, contenido = cliente(metodo, ruta, cuerpo, cabeceras)
        except Exception as e:  # noqa: BLE001
            if i >= 0:
                errores[medidas.categoria(e)] = errores.get(medidas.categoria(e), 0) + 1
            continue
        ms, ms_cpu = (time.perf_counter() - antes) * 1000, (time.process_time() - antes_cpu) * 1000
        despues_servidor = medidas.cpu_de(pid) if pid else None
        if i < 0:
            continue
        if not valido(estado, cab, contenido):
            categoria = f"respuesta inesperada ({estado})"
            errores[categoria] = errores.get(categoria, 0) + 1
            continue
        pared.append(ms)
        cpu.append(ms_cpu)
        tamanos.append(len(contenido))
        if pid and antes_servidor is not None and despues_servidor is not None:
            cpu_servidor += despues_servidor - antes_servidor
    metricas = {"pared": medidas.resumir(pared, "ms", errores),
                "cuerpo": medidas.resumir(tamanos, "bytes", errores)}
    if cliente.modo == "asgi":
        metricas["cpu"] = medidas.resumir(cpu, "ms", errores)
        m = medidas.memoria()
        metricas["rss_proceso_pruebas"] = ({"unidad": "bytes", "valor": m["rss"]} if m else
                                           medidas.no_disponible("bytes", "solo en Windows"))
    else:
        metricas["cpu_servidor_media"] = ({"unidad": "ms", "valor": round(cpu_servidor / len(pared), 2)} if pared and pid
                                          else medidas.no_disponible("ms", "sin muestras"))
        m = medidas.memoria(pid) if pid else None
        metricas["rss_servidor"] = ({"unidad": "bytes", "valor": m["rss"], "pico": m["pico"]} if m else
                                    medidas.no_disponible("bytes", "no se puede leer el proceso"))
    ejecucion.escenario(f"api.{cliente.modo}.{nombre}", metricas, **condiciones)
    p50 = metricas["pared"]["p50"]
    print(f"  api.{cliente.modo}.{nombre}: p50 {p50} ms (n={len(pared)}){' FALLOS ' + str(errores) if errores else ''}",
          flush=True)


def get(ruta, cabeceras=None):
    return lambda: ("GET", ruta, None, cabeceras)


def con_claves(*claves, estado=200):
    def valido(e, _, contenido):
        if e != estado:
            return False
        cuerpo = json.loads(contenido)
        return all(k in cuerpo for k in claves)
    return valido


def con_items(cuantos):
    return lambda e, _, c: e == 200 and len(json.loads(c)["items"]) == cuantos


def dashboard_de(n):
    return lambda e, cab, c: e == 200 and len(json.loads(c)["data"]) == n and bool(cab.get("etag"))


# ------------------------------------------------------------------ escenarios
def lecturas(cliente, ejecucion, conjunto, rapidas, lentas):
    n = conjunto["n"]
    carreras = [a["id"] for a in conjunto["actividades"] if a["datos"]["activityType"]["typeKey"] == "running"][-2:]
    a, b = carreras
    c = dict(actividades=n)

    def medir(nombre, peticion, valido, veces=rapidas, calentamiento=CALENTAMIENTO, **k):
        cronometrar(cliente, ejecucion, nombre, peticion, valido, veces, calentamiento, **c, **k)

    medir("health", get("/health"), con_claves("status"), cache="no aplica")
    medir("dashboard.fresco", get("/dashboard?fresco=true"), dashboard_de(n), veces=lentas, calentamiento=1,
          cache="se reconstruye siempre")
    medir("dashboard.caliente", get("/dashboard"), dashboard_de(n), cache="acierto 200")
    marca = cliente("GET", "/dashboard")[1]["etag"]
    medir("dashboard.304", get("/dashboard", {"If-None-Match": marca}),
          lambda e, _, cuerpo: e == 304 and not cuerpo, cache="acierto 304")
    medir("vistas.caliente", get("/vistas"), con_claves("views", "today"), cache="acierto")
    medir("comparacion.valida", get(f"/comparacion?a={a}&b={b}"), con_claves("resumen"), cache="dashboard en caché")
    medir("comparacion.iguales", get(f"/comparacion?a={a}&b={a}"), con_claves("code", estado=422), veces=lentas)
    medir("comparacion.inexistente", get(f"/comparacion?a={a}&b=1"), con_claves("code", estado=404), veces=lentas)
    medir("notas", get("/notas"), con_items(len(conjunto["notas"])))
    medir("comidas", get("/comidas"), con_items(len(conjunto["comidas"])))
    medir("peso", get("/peso"), con_items(len(conjunto["pesos"])))
    medir("bascula", get("/bascula"), con_items(len(conjunto["bascula"])))
    medir("plan", get("/plan"), con_claves("version", "plan"))


def invalidacion(cliente, ejecucion, instancia, conjunto, lentas):
    """Cada muestra cambia un dato antes de pedir: la caché tiene que reconstruir."""
    con = instancia.conectar()
    n, anterior = conjunto["n"], {}
    try:
        def tocar():
            anterior["marca"] = cliente("GET", "/dashboard")[1].get("etag")
            con.run("UPDATE garmin.pesos SET actualizado = clock_timestamp() "
                    "WHERE fecha = (SELECT max(fecha) FROM garmin.pesos)")

        def nueva(e, cab, cuerpo):
            return dashboard_de(n)(e, cab, cuerpo) and cab["etag"] != anterior["marca"]

        cronometrar(cliente, ejecucion, "dashboard.invalidado", get("/dashboard"), nueva, lentas, preparar=tocar,
                    actividades=n, cache="fallo por cambio de datos")
        cronometrar(cliente, ejecucion, "vistas.invalidado", get("/vistas"), con_claves("views", "today"), lentas,
                    preparar=tocar, actividades=n, cache="fallo por cambio de datos; incluye reconstruir el dashboard")
    finally:
        con.close()


def cambio_de_fecha(cliente, ejecucion, conjunto, lentas):
    """Solo dentro del proceso: se cambia el «hoy» de la caché, no el reloj."""
    cache = cliente.app.state.cache
    original, turno = cache.hoy, [0]

    def otro_dia():
        turno[0] += 1
        cache.hoy = lambda dia=date.today() + timedelta(days=turno[0]): dia

    try:
        cronometrar(cliente, ejecucion, "dashboard.cambio_fecha", get("/dashboard"), dashboard_de(conjunto["n"]),
                    lentas, preparar=otro_dia, actividades=conjunto["n"], cache="fallo por cambio de día")
    finally:
        cache.hoy = original


def escrituras(cliente, ejecucion, conjunto, veces):
    """Crear, cambiar y borrar cosas inventadas; cada operación se cronometra por separado."""
    hoy = date.today()
    estado = {}
    c = dict(actividades=conjunto["n"], cache="no aplica")

    def ciclo(prefijo, pasos):
        muestras = {nombre: ([], {}) for nombre, *_ in pasos}
        for _ in range(veces):
            for nombre, peticion, esperado, guardar in pasos:
                metodo, ruta, cuerpo = peticion()
                antes = time.perf_counter()
                codigo, _, contenido = cliente(metodo, ruta, cuerpo)
                ms = (time.perf_counter() - antes) * 1000
                pared, errores = muestras[nombre]
                if codigo != esperado:
                    errores[f"respuesta inesperada ({codigo})"] = errores.get(f"respuesta inesperada ({codigo})", 0) + 1
                    continue
                pared.append(ms)
                if guardar:
                    guardar(json.loads(contenido))
        for nombre, (pared, errores) in muestras.items():
            ejecucion.escenario(f"api.{cliente.modo}.{prefijo}.{nombre}",
                                {"pared": medidas.resumir(pared, "ms", errores)}, **c)
            print(f"  api.{cliente.modo}.{prefijo}.{nombre}: p50 {medidas.percentil(pared, 50) or 0:.1f} ms"
                  f"{' FALLOS ' + str(errores) if errores else ''}", flush=True)

    guardar_id = lambda r: estado.update(id=r["id"])
    ciclo("notas", [
        ("crear", lambda: ("POST", "/notas", {"fecha": hoy.isoformat(), "texto": "Nota medida"}), 200, guardar_id),
        ("cambiar", lambda: ("PATCH", f"/notas/{estado['id']}", {"texto": "Nota cambiada"}), 200, None),
        ("borrar", lambda: ("DELETE", f"/notas/{estado['id']}", None), 200, None)])
    ciclo("comidas", [
        ("crear", lambda: ("POST", "/comidas", {"fecha": hoy.isoformat(), "momento": 1, "texto": "Comida medida"}),
         200, guardar_id),
        ("cambiar", lambda: ("PATCH", f"/comidas/{estado['id']}", {"momento": 2, "texto": "Comida cambiada"}), 200, None),
        ("borrar", lambda: ("DELETE", f"/comidas/{estado['id']}", None), 200, None)])
    libre = (hoy - timedelta(days=3)).isoformat()  # las mediciones inventadas van de siete en siete desde hoy
    ciclo("peso", [
        ("poner", lambda: ("PUT", f"/peso/{libre}", {"kg": 70.5}), 200, None),
        ("borrar", lambda: ("DELETE", f"/peso/{libre}", None), 200, None)])
    ciclo("bascula", [
        ("poner", lambda: ("PUT", f"/bascula/{libre}", {"peso": 70.5, "grasa": 15.0}), 200, None),
        ("borrar", lambda: ("DELETE", f"/bascula/{libre}", None), 200, None)])

    plan = json.loads(cliente("GET", "/plan")[2])
    dia = hoy.isoformat()
    datos = plan["plan"]["dias"][dia]
    estado.update(version=plan["version"], vuelta=0)
    version = lambda r: estado.update(version=r["version"])

    def distinto():
        estado["vuelta"] += 1
        return {**datos, "label": f"Rodaje medido {estado['vuelta']}"}

    ciclo("plan", [
        ("cambiar", lambda: ("PATCH", "/plan", {"expected_version": estado["version"], "seccion": "dias",
                                                "clave": dia, "datos": distinto()}), 200, version),
        ("borrar", lambda: ("DELETE", f"/plan/dias/{dia}?expected_version={estado['version']}", None), 200, version),
        ("poner", lambda: ("PUT", f"/plan/dias/{dia}", {"expected_version": estado["version"], "datos": distinto()}),
         200, version),
        ("version_obsoleta", lambda: ("PATCH", "/plan", {"expected_version": "0" * 64, "seccion": "dias",
                                                         "clave": dia, "datos": datos}), 409, None)])


def en_frio(entorno, ejecucion, conjunto, lentas):
    """Un servidor recién arrancado cada vez: la primera petición de cada ruta."""
    for ruta, valido in (("dashboard", dashboard_de(conjunto["n"])), ("vistas", con_claves("views", "today"))):
        pared, errores = [], {}
        for _ in range(lentas):
            with Servicios(entorno) as s:
                antes = time.perf_counter()
                estado, cab, cuerpo = Http(s)("GET", f"/{ruta}")
                ms = (time.perf_counter() - antes) * 1000
            if valido(estado, cab, cuerpo):
                pared.append(ms)
            else:
                errores[f"respuesta inesperada ({estado})"] = errores.get(f"respuesta inesperada ({estado})", 0) + 1
        ejecucion.escenario(f"api.http.{ruta}.frio", {"pared": medidas.resumir(pared, "ms", errores)},
                            actividades=conjunto["n"], cache="proceso nuevo")
        print(f"  api.http.{ruta}.frio: p50 {medidas.percentil(pared, 50) or 0:.0f} ms (n={len(pared)})", flush=True)


def concurrencia(cliente, ejecucion, conjunto, a_la_vez=8, rondas=5):
    """Varias peticiones del dashboard a la vez: la caché las atiende de una en una."""
    individuales, rondas_ms, errores = [], [], {}

    def una():
        antes = time.perf_counter()
        estado, _, _ = cliente("GET", "/dashboard")
        if estado == 200:
            individuales.append((time.perf_counter() - antes) * 1000)
        else:
            errores[f"respuesta inesperada ({estado})"] = errores.get(f"respuesta inesperada ({estado})", 0) + 1

    for _ in range(rondas):
        hilos = [threading.Thread(target=una) for _ in range(a_la_vez)]
        antes = time.perf_counter()
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()
        rondas_ms.append((time.perf_counter() - antes) * 1000)
    ejecucion.escenario(f"api.http.dashboard.concurrente{a_la_vez}",
                        {"pared": medidas.resumir(individuales, "ms", errores),
                         "ronda_completa": medidas.resumir(rondas_ms, "ms")},
                        actividades=conjunto["n"], cache="acierto 200", a_la_vez=a_la_vez)
    print(f"  api.http.dashboard.concurrente{a_la_vez}: p50 {medidas.percentil(individuales, 50) or 0:.0f} ms", flush=True)


def sin_opcionales(instancia, ejecucion, conjunto):
    """Solo actividades sin detalle, el diario y el plan: sin métricas, peso, báscula, notas ni comidas."""
    escaso = {**conjunto, "actividades": [{**a, "detalle": "null"} for a in conjunto["actividades"]],
              "metricas": [], "pesos": [], "bascula": [], "notas": [], "comidas": []}
    fixtures.cargar(instancia, escaso)
    with Servicios(instancia.entorno()) as s:
        cliente = Http(s)
        cronometrar(cliente, ejecucion, "escasa.dashboard.fresco", get("/dashboard?fresco=true"),
                    dashboard_de(conjunto["n"]), LENTAS, 1, base="sin datos opcionales ni detalle")
        cronometrar(cliente, ejecucion, "escasa.vistas", get("/vistas"), con_claves("views", "today"), LENTAS, 1,
                    base="sin datos opcionales ni detalle")


def vacia_y_sin_base(instancia, ejecucion):
    """Base sin datos y base que no contesta: lo que responde la API, sin recurrir a ninguna otra."""
    con = instancia.conectar()
    try:
        fixtures.vaciar(con)
    finally:
        con.close()
    with Servicios(instancia.entorno()) as s:
        cliente = Http(s)
        sin_datos = lambda e, _, c: e == 503 and json.loads(c)["code"] == "sin_datos"
        for nombre, ruta, valido in (("dashboard", "/dashboard", sin_datos), ("notas", "/notas", con_items(0)),
                                     ("comidas", "/comidas", con_items(0)), ("peso", "/peso", con_items(0)),
                                     ("bascula", "/bascula", con_items(0))):
            cronometrar(cliente, ejecucion, f"vacia.{nombre}", get(ruta), valido, LENTAS, 1, base="sin datos")
    caida = {**instancia.entorno(),
             "GARMIN_DB_URL": f"postgresql://postgres:sin-clave@127.0.0.1:{aislamiento.puerto_nuevo()}/auditoria"}
    with Servicios(caida) as s:
        cliente = Http(s)
        for nombre, ruta in (("dashboard", "/dashboard"), ("notas", "/notas"), ("plan", "/plan")):
            cronometrar(cliente, ejecucion, f"sin_base.{nombre}", get(ruta),
                        lambda e, _, c: e == 503 and b"postgresql://" not in c, LENTAS, base="apagada")


def ejecutar(o):
    rapidas, lentas = o.repeticiones or RAPIDAS, min(o.repeticiones or LENTAS, LENTAS)
    veces = min(o.repeticiones or ESCRITURAS, ESCRITURAS)
    ejecucion = medidas.Ejecucion("api", tamano=o.tamano, semilla=o.semilla, rapidas=rapidas, lentas=lentas)
    conjunto = fixtures.generar(o.tamano, o.semilla)
    ejecucion.datos["datos"] = fixtures.manifiesto(conjunto)
    with aislamiento.Instancia() as instancia:
        fixtures.cargar(instancia, conjunto)
        with instancia.activa():
            asgi = Asgi()
            try:
                lecturas(asgi, ejecucion, conjunto, rapidas, lentas)
                invalidacion(asgi, ejecucion, instancia, conjunto, lentas)
                cambio_de_fecha(asgi, ejecucion, conjunto, lentas)
                escrituras(asgi, ejecucion, conjunto, veces)
            finally:
                asgi.cerrar()
        fixtures.cargar(instancia, conjunto)  # las escrituras no dejan rastro en lo que sigue
        with Servicios(instancia.entorno()) as s:
            http = Http(s)
            lecturas(http, ejecucion, conjunto, rapidas, lentas)
            invalidacion(http, ejecucion, instancia, conjunto, lentas)
            concurrencia(http, ejecucion, conjunto)
            escrituras(http, ejecucion, conjunto, veces)
        fixtures.cargar(instancia, conjunto)
        en_frio(instancia.entorno(), ejecucion, conjunto, lentas)
        sin_opcionales(instancia, ejecucion, conjunto)
        vacia_y_sin_base(instancia, ejecucion)
    return {"backend.json": ejecucion}
