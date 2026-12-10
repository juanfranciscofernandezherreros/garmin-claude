"""Qué le pide la API a la base en cada operación (spec 0096, T015 y T018).

Envuelve, solo en este proceso, la conexión y las consultas de pg8000: cuántas conexiones, cuántas consultas, cuánto
tarda la ida y vuelta (no es el tiempo del servidor), filas y tamaño aproximado (longitud del resultado en JSON).
Aparte, EXPLAIN (ANALYZE, BUFFERS) de las consultas de lectura sobre la base desechable. Nunca de una escritura.
"""
import contextlib
import json
import re
import time

from . import aislamiento, fixtures, medidas
from .api import Asgi

REPETICIONES = 5
OPERACIONES = {
    "dashboard.reconstruir": "/dashboard?fresco=true", "dashboard.caliente": "/dashboard", "vistas.caliente": "/vistas",
    "notas": "/notas", "comidas": "/comidas", "peso": "/peso", "bascula": "/bascula", "plan": "/plan",
}


def normalizar(consulta):
    """La consulta sin literales ni saltos: sirve de huella y no lleva datos."""
    texto = re.sub(r"'(?:[^']|'')*'", "'?'", " ".join(consulta.split()))
    return re.sub(r"(?<![\w:])\d+(?![\w])", "?", texto)


def es_lectura(consulta):
    """Solo un SELECT sin nada que escriba puede pasar por EXPLAIN ANALYZE, que lo ejecuta."""
    texto = " ".join(consulta.split()).upper()
    return texto.startswith("SELECT ") and not re.search(r"\b(INSERT|UPDATE|DELETE|TRUNCATE|DROP|ALTER|CREATE|NEXTVAL|FOR UPDATE)\b", texto) and ";" not in texto


class Registro:
    def __init__(self):
        self.consultas, self.conexiones = [], []


@contextlib.contextmanager
def anotar():
    """Mientras dura el bloque, cada conexión y cada consulta quedan apuntadas."""
    import pg8000.native
    registro = Registro()
    original_run, original_init = pg8000.native.Connection.run, pg8000.native.Connection.__init__

    def init(self, *args, **kwargs):
        antes = time.perf_counter()
        original_init(self, *args, **kwargs)
        registro.conexiones.append((time.perf_counter() - antes) * 1000)

    def run(self, consulta, *args, **kwargs):
        antes = time.perf_counter()
        filas = original_run(self, consulta, *args, **kwargs)
        ms = (time.perf_counter() - antes) * 1000
        registro.consultas.append({"sql": consulta, "parametros": kwargs, "ms": ms, "filas": len(filas or []),
                                   "bytes": len(json.dumps(filas, default=str)) if filas else 0})
        return filas

    pg8000.native.Connection.__init__, pg8000.native.Connection.run = init, run
    try:
        yield registro
    finally:
        pg8000.native.Connection.__init__, pg8000.native.Connection.run = original_init, original_run


def _nodos(plan):
    yield {k: plan.get(k) for k in ("Node Type", "Relation Name", "Index Name", "Actual Rows", "Actual Total Time")
           if plan.get(k) is not None}
    for hijo in plan.get("Plans", []):
        yield from _nodos(hijo)


def explicar(con, consulta, parametros):
    if not es_lectura(consulta):
        raise ValueError("EXPLAIN ANALYZE solo de lecturas")
    salida = con.run("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + consulta, **parametros)[0][0]
    p = (json.loads(salida) if isinstance(salida, str) else salida)[0]
    raiz = p["Plan"]
    return {"planificacion_ms": p.get("Planning Time"), "ejecucion_ms": p.get("Execution Time"),
            "bloques_en_cache": raiz.get("Shared Hit Blocks"), "bloques_leidos": raiz.get("Shared Read Blocks"),
            "nodos": list(_nodos(raiz))}


def ejecutar(o):
    n = o.repeticiones or REPETICIONES
    ejecucion = medidas.Ejecucion("sql", tamano=o.tamano, semilla=o.semilla, repeticiones=n)
    conjunto = fixtures.generar(o.tamano, o.semilla)
    ejecucion.datos["datos"] = fixtures.manifiesto(conjunto)
    vistas, planes = {}, []
    with aislamiento.Instancia() as instancia:
        fixtures.cargar(instancia, conjunto)
        with instancia.activa():
            api = Asgi()
            try:
                for nombre, ruta in OPERACIONES.items():
                    api("GET", ruta.partition("?")[0])  # calienta la caché antes de apuntar
                    totales, conexiones, por_consulta, cuenta = [], [], {}, set()
                    filas = tamano = 0
                    for _ in range(n):
                        with anotar() as r:
                            estado = api("GET", ruta)[0]
                        if estado != 200:
                            raise RuntimeError(f"{nombre} responde {estado}")
                        totales.append(sum(q["ms"] for q in r.consultas))
                        conexiones.append(sum(r.conexiones))
                        cuenta.add((len(r.conexiones), len(r.consultas)))
                        filas = sum(q["filas"] for q in r.consultas)
                        tamano = sum(q["bytes"] for q in r.consultas)
                        for q in r.consultas:
                            huella = normalizar(q["sql"])
                            por_consulta.setdefault(huella, []).append(q)
                            vistas.setdefault(huella, q)
                    abiertas, hechas = max(cuenta)
                    ejecucion.escenario(
                        f"sql.{nombre}",
                        {"abrir_conexiones": medidas.resumir(conexiones, "ms"),
                         "consultas_ida_y_vuelta": medidas.resumir(totales, "ms"),
                         "conexiones": {"unidad": "conexiones", "valor": abiertas},
                         "consultas": {"unidad": "consultas", "valor": hechas},
                         "filas": {"unidad": "filas", "valor": filas},
                         "volumen_aproximado": {"unidad": "bytes", "valor": tamano}},
                        actividades=o.tamano,
                        detalle=[{"sql": h[:300], "veces_por_peticion": len(q) // n, "filas": q[-1]["filas"],
                                  "bytes": q[-1]["bytes"],
                                  "ms_p50": round(medidas.percentil([x["ms"] for x in q], 50), 2)}
                                 for h, q in por_consulta.items()])
                    print(f"  sql.{nombre}: {abiertas} conexiones ({medidas.percentil(conexiones, 50):.0f} ms), "
                          f"{hechas} consultas ({medidas.percentil(totales, 50):.0f} ms), {filas} filas, {tamano // 1000} kB",
                          flush=True)
            finally:
                api.cerrar()
        con = instancia.conectar()
        try:
            for huella, q in vistas.items():
                if es_lectura(q["sql"]):
                    planes.append({"sql": huella[:300], **explicar(con, q["sql"], q["parametros"])})
        finally:
            con.close()
    ejecucion.datos["planes"] = planes
    ejecucion.datos["cobertura"] = (f"{len(vistas)} consultas distintas vistas; {len(planes)} con EXPLAIN. Quedan fuera "
                                    "las escrituras y las órdenes de transacción.")
    return {"sql.json": ejecucion}
