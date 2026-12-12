"""La orden de la auditoría de rendimiento (spec 0096, T010). Solo datos inventados.

  .\\.venv\\Scripts\\python.exe -m backend.tests.performance.auditoria --perfil smoke
  .\\.venv\\Scripts\\python.exe -m backend.tests.performance.auditoria --perfil base --salida CARPETA [--capa api]

Salida: 0 bien; 1 alguna medición ha fallado; 2 argumentos no válidos o capa que no existe. Sin --salida no se
guardan evidencias. «smoke» comprueba que la infraestructura funciona: no mide rendimiento.
"""
import argparse
import importlib
import importlib.util
import sys
import tempfile
import time
from pathlib import Path

from . import aislamiento, fixtures, medidas

# Cada capa es un módulo con ejecutar(opciones) -> {nombre_de_fichero: Ejecucion}
CAPAS = ("arranque", "api", "sql", "perfiles", "web", "escala", "sync")
PERFILES = {"base": ("arranque", "api", "sql", "perfiles", "web", "sync"), "completo": CAPAS}


def analizar(argumentos):
    ap = argparse.ArgumentParser(prog="auditoria", description="Auditoría de rendimiento con datos inventados.")
    ap.add_argument("--perfil", choices=("smoke", *PERFILES), required=True)
    ap.add_argument("--capa", action="append", choices=CAPAS, help="solo estas capas (se puede repetir)")
    ap.add_argument("--tamano", type=int, default=500, choices=fixtures.TAMANOS, help="actividades inventadas")
    ap.add_argument("--escala-tamano", type=int, choices=fixtures.TAMANOS,
                    help="en la capa escala, medir solo este tamaño (queda anotado)")
    ap.add_argument("--semilla", type=int, default=96)
    ap.add_argument("--repeticiones", type=int, help="cambia las muestras por escenario (queda anotado)")
    ap.add_argument("--salida", type=Path, help="carpeta donde guardar las evidencias")
    o = ap.parse_args(argumentos)
    if o.repeticiones is not None and o.repeticiones < 1:
        ap.error("--repeticiones tiene que ser 1 o más")
    return o


def smoke(o):
    """Instancia, datos, una lectura del dashboard y limpieza."""
    t = time.perf_counter()
    with aislamiento.Instancia() as instancia:
        fixtures.cargar(instancia, fixtures.generar(100, o.semilla))
        with instancia.activa():
            from app.services import dashboard_service
            filas = len(dashboard_service.respuesta().data)
        carpeta = instancia.carpeta
    if filas != 100:
        raise RuntimeError("el dashboard no devuelve las actividades cargadas")
    if carpeta.exists():
        raise RuntimeError("la instancia no se ha limpiado")
    print(f"smoke: OK (100 actividades inventadas, {time.perf_counter() - t:.0f} s; no mide rendimiento)")


def modulo(capa):
    nombre = f"{__package__}.{capa}"
    return importlib.import_module(nombre) if importlib.util.find_spec(nombre) else None


def main(argumentos=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # la consola de Windows no es UTF-8
    o = analizar(argumentos)
    if o.perfil == "smoke":
        try:
            smoke(o)
        except Exception as e:  # noqa: BLE001
            print(f"smoke: ERROR ({medidas.categoria(e)})")
            return 1
        return 0
    capas = o.capa or PERFILES[o.perfil]
    modulos = {c: modulo(c) for c in capas}
    faltan = [c for c, mod in modulos.items() if mod is None]
    if faltan:
        print(f"Capas todavía sin implementar: {', '.join(faltan)}. No se ha medido nada.")
        return 2
    salida = o.salida or Path(tempfile.mkdtemp(prefix="garmin-claude-resultados-"))
    fallos = 0
    for capa, mod in modulos.items():
        print(f"== {capa}", flush=True)
        try:
            ejecuciones = mod.ejecutar(o)
        except Exception as e:  # noqa: BLE001 — una capa rota no impide medir las demás
            print(f"{capa}: ERROR ({medidas.categoria(e)}: {e})")
            fallos += 1
            continue
        for nombre, ejecucion in ejecuciones.items():
            ejecucion.guardar(salida / nombre)
            malos = sum(m.get("errores") is not None and bool(m["errores"])
                        for esc in ejecucion.datos["escenarios"] for m in esc["metricas"].values() if isinstance(m, dict))
            print(f"{capa}: {len(ejecucion.datos['escenarios'])} escenarios, {malos} métricas con fallos: {nombre}")
            fallos += bool(malos)
    if not o.salida:
        print("Sin --salida: los resultados quedan en una carpeta temporal.")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
