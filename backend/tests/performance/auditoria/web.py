"""La web en las diez pestañas (spec 0096, T020–T024). Lanza frontend/tests/performance/auditoria.cjs y resume.

  fixtures   respuestas guardadas: lo que cuesta la web sola
  conectado  web en 5180 y API en 5182 sobre la base desechable (si están ocupados, no mide)
Matriz: 10 pestañas × 3 tamaños de pantalla × claro y oscuro, sin frenar la CPU; aparte, móvil claro con CPU ×4.
Es un móvil emulado, no un teléfono. La latencia de una interacción es sintética: no es el INP de usuarios.
"""
import gzip
import json
import shutil
import subprocess
import sys
import uuid

from app.config.settings import PUERTO_API, PUERTO_FRONTEND

from . import RAIZ, aislamiento, arranque, fixtures, medidas
from .servicios import Servicios, pedir

FRONTEND = RAIZ / "frontend"
SCRIPT = FRONTEND / "tests" / "performance" / "auditoria.cjs"
MUESTRAS = 10


def node(entorno, *argumentos, limite=7200, callado=False):
    programa = shutil.which("node")
    if not programa:
        raise RuntimeError("falta Node")
    entorno = {**entorno, "PYTHON": sys.executable}
    return subprocess.run([programa, str(SCRIPT), *argumentos], cwd=FRONTEND, env=entorno, timeout=limite,
                          text=True, encoding="utf-8", capture_output=callado)


def correr(entorno, carpeta, modo, *argumentos):
    """El JSON de muestras de una pasada del navegador."""
    salida = carpeta / f"muestras-{uuid.uuid4().hex}.json"
    r = node(entorno, "--modo", modo, "--salida", str(salida), *argumentos)
    if r.returncode or not salida.exists():
        raise RuntimeError(f"la medición web en modo {modo} no ha terminado")
    return json.loads(salida.read_text(encoding="utf-8"))


def anotar(ejecucion, datos, **condiciones):
    ejecucion.datos.setdefault("navegador", {"navegador": datos["navegador"], "node": datos["node"]})
    ejecucion.datos.setdefault("pasadas", []).append(
        {k: datos[k] for k in ("modo", "cpu", "muestras", "combinaciones", "fallos")})
    for e in datos["escenarios"]:
        errores = e["errores"] or None
        metricas = {nombre: medidas.resumir(m["valores"], m["unidad"], errores) if m["valores"]
                    else medidas.no_disponible(m["unidad"], "el navegador no lo da")
                    for nombre, m in e["muestras"].items()}
        if not metricas:
            metricas = ({"latencia": medidas.resumir([], "ms", errores)} if errores
                        else {"latencia": medidas.no_disponible("ms", f"no aplica: {e.get('noAplica', 'sin muestras')}")})
        ejecucion.escenario(e["scenario_id"], metricas, **e["condiciones"], **condiciones)


def paquete(dist):
    """Tamaño de cada fichero de la web compilada, tal cual y comprimido con gzip -9 (el servidor local no comprime)."""
    ficheros = []
    for f in sorted(p for p in dist.rglob("*") if p.is_file() and p.suffix in (".js", ".css", ".html")):
        contenido = f.read_bytes()
        ficheros.append({"fichero": f.relative_to(dist).as_posix(), "bytes": len(contenido),
                         "bytes_gzip": len(gzip.compress(contenido, 9))})
    return {"ficheros": ficheros, "total_bytes": sum(x["bytes"] for x in ficheros),
            "total_gzip": sum(x["bytes_gzip"] for x in ficheros)}


def pasadas(muestras):
    n = str(muestras)
    return (["--muestras", n, "--cpu", "1"],
            ["--muestras", n, "--cpu", "4", "--vistas", "movil", "--temas", "light"])


def ejecutar(o):
    arranque.comprobar_puertos()
    n = o.repeticiones or MUESTRAS
    con_fixtures = medidas.Ejecucion("web-fixtures", muestras=n)
    conectada = medidas.Ejecucion("web-conectado", tamano=o.tamano, semilla=o.semilla, muestras=n)
    conjunto = fixtures.generar(o.tamano, o.semilla)
    conectada.datos["datos"] = fixtures.manifiesto(conjunto)
    with aislamiento.Instancia() as instancia:
        fixtures.cargar(instancia, conjunto)
        entorno, carpeta = instancia.entorno(), instancia.carpeta
        for argumentos in pasadas(n):
            anotar(con_fixtures, correr(entorno, carpeta, "fixtures", *argumentos))
        dist = carpeta / "web"
        arranque.montar(entorno, dist, False)
        con_fixtures.datos["paquete"] = conectada.datos["paquete"] = paquete(dist)
        with Servicios(entorno, dist=dist, puerto_api=PUERTO_API, puerto_web=PUERTO_FRONTEND) as s:
            marca = f"marca-auditoria-{uuid.uuid4().hex}"
            estado = pedir(s.url("/notas"), "POST", {"fecha": conjunto["notas"][0]["fecha"], "texto": marca})[0]
            if estado != 200:
                raise aislamiento.SinAislamiento("no se ha podido marcar la instancia")
            for argumentos in pasadas(n):
                anotar(conectada, correr({**entorno, "AUDITORIA_MARCA": marca}, carpeta, "conectado", *argumentos),
                       actividades=o.tamano)
    return {"frontend-fixtures.json": con_fixtures, "frontend-conectado.json": conectada}
