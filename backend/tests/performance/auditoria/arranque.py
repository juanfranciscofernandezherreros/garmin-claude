"""Cuánto se tarda en abrir el dashboard (spec 0096, T011 y T012): las fases del lanzador, medidas desde fuera.

Hace lo que servidor_local.py (montar la página, arrancar web y API en 5180 y 5182) con procesos propios y la base
desechable. Si esos puertos están ocupados (el dashboard abierto), no mide.
  frio        compila la web de nuevo (en una copia temporal, sin tocar dist-react) y arranca procesos nuevos
  reapertura  la web ya compilada y sin cambios, procesos nuevos
No se vacían las cachés del sistema ni se instala nada: npm ci queda fuera.
"""
import json
import shutil
import subprocess
import sys
import time

from app.config.settings import PUERTO_API, PUERTO_FRONTEND

from . import RAIZ, aislamiento, compilacion, fixtures, medidas
from .servicios import Servicios

FRONTEND = RAIZ / "frontend"
REPETICIONES = 5


def comprobar_puertos(libre=aislamiento.puerto_libre):
    ocupados = [p for p in (PUERTO_FRONTEND, PUERTO_API) if not libre(p)]
    if ocupados:
        raise aislamiento.SinAislamiento(
            f"el puerto {ocupados[0]} está ocupado: cierra el dashboard antes de medir el arranque")


def _cronometrar(codigo, argumentos, entorno):
    inicio = time.perf_counter()
    subprocess.run([sys.executable, "-c", codigo, *map(str, argumentos)],
                   cwd=RAIZ, env=entorno, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    return (time.perf_counter() - inicio) * 1000


def montar(entorno, destino, frio, aislar=compilacion.Compilacion, cronometrar=_cronometrar):
    """(ms) de dejar la página lista en `destino`; en frío, compilando en una copia temporal (P28).

    La copia se prepara y se borra fuera del cronómetro; la compilación local (dist-react y su marca) no se toca.
    """
    if not frio:
        return cronometrar("import sys; from frontend import montaje; montaje.construir_dist(sys.argv[1])",
                           [destino], entorno)
    codigo = ("import sys; from pathlib import Path; from frontend import montaje; "
              "montaje.construir_dist(sys.argv[1], compilado=montaje.asegurar('build', raiz=Path(sys.argv[2])))")
    with aislar(FRONTEND) as copia:
        return cronometrar(codigo, [destino, copia.raiz], entorno)


def visible(entorno, url):
    node = shutil.which("node")
    if not node:
        raise RuntimeError("falta Node")
    r = subprocess.run([node, str(FRONTEND / "tests" / "performance" / "visible.cjs"), url], cwd=FRONTEND,
                       env=entorno, capture_output=True, text=True, encoding="utf-8", timeout=150)
    if r.returncode:
        raise RuntimeError("el navegador no ha visto el contenido")
    medida = json.loads(r.stdout.strip().splitlines()[-1])
    if medida["errores"] or medida["ajenas"]:
        raise RuntimeError("la página ha dado errores o ha intentado salir a la red")
    return medida


def una_vez(entorno, destino, frio):
    montaje_ms = montar(entorno, destino, frio)
    with Servicios(entorno, dist=destino, puerto_api=PUERTO_API, puerto_web=PUERTO_FRONTEND) as s:
        pagina = visible(entorno, f"http://127.0.0.1:{PUERTO_FRONTEND}/")
    return {"montaje": montaje_ms, "web_lista": s.ms_web, "api_lista": s.ms_api,
            "contenido_visible": pagina["visibleMs"], "dcl": pagina["dclMs"], "peticion_dashboard": pagina["dashboardMs"],
            "total": montaje_ms + max(s.ms_api, s.ms_web) + pagina["visibleMs"]}


def ejecutar(o):
    comprobar_puertos()
    n = o.repeticiones or REPETICIONES
    ejecucion = medidas.Ejecucion("arranque", tamano=o.tamano, semilla=o.semilla, repeticiones=n)
    conjunto = fixtures.generar(o.tamano, o.semilla)
    ejecucion.datos["datos"] = fixtures.manifiesto(conjunto)
    with aislamiento.Instancia() as instancia:
        fixtures.cargar(instancia, conjunto)
        entorno, destino = instancia.entorno(), instancia.carpeta / "web"
        for nombre, frio in (("arranque.frio", True), ("arranque.reapertura", False)):
            muestras, errores = {}, {}
            for _ in range(n):
                try:
                    comprobar_puertos()
                    for clave, valor in una_vez(entorno, destino, frio).items():
                        muestras.setdefault(clave, []).append(valor)
                except aislamiento.SinAislamiento:
                    raise
                except Exception as e:  # noqa: BLE001
                    errores[medidas.categoria(e)] = errores.get(medidas.categoria(e), 0) + 1
            ejecucion.escenario(nombre, {k: medidas.resumir(v, "ms", errores) for k, v in muestras.items()}
                                or {"total": medidas.resumir([], "ms", errores)},
                                actividades=o.tamano, compila=frio, navegador="Edge sin ventana, 1440x900")
            total = muestras.get("total", [])
            print(f"  {nombre}: total p50 {medidas.percentil(total, 50) or 0:.0f} ms (n={len(total)})", flush=True)
    return {"arranque.json": ejecucion}
