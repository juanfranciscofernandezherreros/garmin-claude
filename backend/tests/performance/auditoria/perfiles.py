"""En qué se va el tiempo por dentro (spec 0096, T016). Es diagnóstico: no se mezcla con la línea base.

Cada fase se llama por separado, con la salida de la anterior, así que los tiempos son exclusivos y se pueden sumar
(salvo las marcadas como «incluye»). La memoria de Python (tracemalloc) y cProfile van en pasadas aparte, porque
frenan la ejecución; el sobrecoste de cProfile se mide.
"""
import contextlib
import cProfile
import io
import pstats
import tracemalloc
from datetime import datetime
from pathlib import Path

from . import RAIZ, aislamiento, fixtures, medidas
from .api import Asgi

REPETICIONES = 5


def fases(instancia):
    """[(nombre, función, nota)] en el orden en que las ejecuta la API. Cada una deja su resultado en `r`."""
    from app.domain.calculations import datos_garmin as dg
    from app.repositories import connection, garmin_data, huella, training_plan
    from app.services import dashboard_cache, dashboard_service, vistas_service
    from app.schemas.vistas import VistasResponse
    r = {}

    def guardar(clave, funcion):
        def paso():
            r[clave] = funcion()
        return paso

    def conexion():
        connection.conectar().close()

    def validar():
        with contextlib.redirect_stdout(io.StringIO()):
            training_plan.es_valido(r["plan"])

    def interno():
        dg.comprobar_textos(r["plan"])
        return dg.plan_interno(training_plan.resolver(r["plan"]))

    def entrenador():
        filas, detalle, pl = r["componer"]
        lthr = (r["bd"]["metricas"].get("perfil") or {}).get("userData", {}).get("lactateThresholdHeartRate")
        pl["coach"] = dashboard_service._entrenador(filas, detalle, pl, lthr)

    def vistas():
        d = r["respuesta"]
        return vistas_service.componer(d.data, d.details, d.plan, datetime.now().astimezone())

    return [
        ("abrir_conexion", conexion, "una conexión nueva y cerrarla"),
        ("huella_sql", guardar("huella", huella.leer), "incluye abrir una conexión"),
        ("escaneo_de_codigo", guardar("codigo", dashboard_cache.codigo_en_disco), "se hace en cada petición, haya caché o no"),
        ("leer_todo", guardar("bd", garmin_data.leer_todo), "incluye abrir una conexión y convertir el JSON"),
        ("leer_plan", guardar("plan", training_plan.leer), "incluye abrir una conexión"),
        ("validar_plan", validar, ""),
        ("preparar_plan", guardar("interno", interno), ""),
        ("componer_datos", guardar("componer", lambda: dg.componer(r["bd"], r["interno"])), ""),
        ("entrenador", entrenador, ""),
        ("crear_respuesta", guardar("respuesta", lambda: dashboard_service.componer_respuesta(
            *r["componer"], datetime.now().astimezone())), "modelo Pydantic"),
        ("serializar_dashboard", guardar("json", lambda: r["respuesta"].model_dump_json()), "a JSON"),
        ("componer_vistas", guardar("vistas", vistas), ""),
        ("serializar_vistas", guardar("json_vistas", lambda: VistasResponse.model_validate(r["vistas"], from_attributes=True)
                                      .model_dump_json()), ""),
    ], r


def hipotesis_conexion(instancia, n):
    """Cuánto cuesta abrir la conexión y cuánto de ello es preparar TLS, que en loopback no se usa."""
    import socket
    import ssl

    import pg8000.native
    datos = dict(user="postgres", password="sin-clave", host=aislamiento.LOCAL, port=instancia.puerto,
                 database=aislamiento.BASE_DATOS, timeout=20)
    abierta = instancia.conectar()
    casos = {
        "como_la_aplicacion": lambda: pg8000.native.Connection(**datos).close(),
        "sin_tls": lambda: pg8000.native.Connection(ssl_context=False, **datos).close(),
        "solo_contexto_tls": ssl.create_default_context,
        "solo_tcp": lambda: socket.create_connection((aislamiento.LOCAL, instancia.puerto)).close(),
        "consulta_en_conexion_abierta": lambda: abierta.run("SELECT 1"),
    }
    try:
        return {nombre: medidas.medir(accion, n, calentamiento=3) for nombre, accion in casos.items()}
    finally:
        abierta.close()


def _nombre(funcion):
    fichero, linea, nombre = funcion
    ruta = Path(fichero)
    corto = ruta.relative_to(RAIZ).as_posix() if ruta.is_absolute() and ruta.is_relative_to(RAIZ) else ruta.name
    return f"{corto}:{nombre}"


def ejecutar(o):
    n = o.repeticiones or REPETICIONES
    ejecucion = medidas.Ejecucion("perfiles", tamano=o.tamano, semilla=o.semilla, repeticiones=n)
    conjunto = fixtures.generar(o.tamano, o.semilla)
    ejecucion.datos["datos"] = fixtures.manifiesto(conjunto)
    with aislamiento.Instancia() as instancia:
        fixtures.cargar(instancia, conjunto)
        del conjunto
        with instancia.activa():
            pasos, r = fases(instancia)
            for nombre, funcion, nota in pasos:
                funcion()  # calentamiento
                m = medidas.medir(funcion, n)
                tracemalloc.start()
                funcion()
                pico = tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
                m["memoria_python_pico"] = {"unidad": "bytes", "valor": pico}
                if nombre.startswith("serializar"):
                    m["tamano"] = {"unidad": "bytes", "valor": len(r["json" if nombre == "serializar_dashboard" else "json_vistas"].encode())}
                ejecucion.escenario(f"perfil.{nombre}", m, actividades=o.tamano, nota=nota)
                print(f"  perfil.{nombre}: {m['pared']['p50']} ms (CPU {m['cpu']['p50']} ms), pico {pico / 1e6:.1f} MB", flush=True)

            for nombre, m in hipotesis_conexion(instancia, max(n, 20)).items():
                ejecucion.escenario(f"perfil.conexion.{nombre}", m, nota="prueba de la hipótesis: no cambia la aplicación")
                print(f"  perfil.conexion.{nombre}: {m['pared']['p50']} ms (CPU media aprox. {m['cpu']['p50']} ms)", flush=True)

            # La petición completa, con y sin cProfile
            api = Asgi()
            try:
                pedir = lambda: api("GET", "/dashboard?fresco=true")
                pedir()
                sin = medidas.medir(pedir, n)
                perfilador = cProfile.Profile()
                from app.services import dashboard_service

                def con_perfil():
                    perfilador.runcall(dashboard_service.respuesta)

                base = medidas.medir(dashboard_service.respuesta, n)
                perfilado = medidas.medir(con_perfil, n)
                estadisticas = pstats.Stats(perfilador).stats
            finally:
                api.cerrar()
            ejecucion.escenario("perfil.peticion_reconstruida", sin, actividades=o.tamano, nota="GET /dashboard?fresco=true")
            ejecucion.escenario("perfil.construir_sin_perfilador", base, actividades=o.tamano, nota="dashboard_service.respuesta()")
            ejecucion.escenario("perfil.construir_con_cprofile", perfilado, actividades=o.tamano, nota="la misma, perfilada")
            sobrecoste = perfilado["pared"]["p50"] / base["pared"]["p50"] - 1
            ejecucion.datos["sobrecoste_cprofile"] = round(sobrecoste, 3)
            print(f"  sobrecoste de cProfile: {sobrecoste:.0%}", flush=True)
            for orden, indice in (("tiempo_propio", 2), ("tiempo_acumulado", 3)):
                mayores = sorted(estadisticas.items(), key=lambda x: -x[1][indice])[:15]
                ejecucion.datos[f"cprofile_{orden}"] = [
                    {"funcion": _nombre(f), "llamadas": v[1] // n, "ms_por_peticion": round(v[indice] / n * 1000, 1)}
                    for f, v in mayores]
    ejecucion.datos["no_observable"] = ("La serialización que hace FastAPI dentro de la petición no se aísla sin tocar "
                                        "la aplicación: se aproxima con model_dump_json y se contrasta con la petición completa.")
    return {"perfiles.json": ejecucion}
