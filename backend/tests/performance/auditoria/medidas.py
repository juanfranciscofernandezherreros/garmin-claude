"""Cronómetro, estadística y formato de las evidencias (spec 0096, T008). Formato 1 de data-model.md.

Percentiles por rango más cercano; p95 solo con 20 muestras buenas o más y p99 con 200. Lo que no se puede medir es
None con su motivo, nunca 0. Antes de escribir se comprueba que no salga ninguna cadena, ruta ni nombre del equipo.
"""
import ctypes
import getpass
import hashlib
import json
import math
import os
import platform
import secrets
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from . import RAIZ

FORMATO = 2  # 2 añade «procedencia» (spec 0096, P27); las evidencias de formato 1 siguen siendo válidas
METODO = "rango más cercano"
MINIMO = {50: 1, 95: 20, 99: 200}


def percentil(muestras, p):
    if not muestras:
        return None
    orden = sorted(muestras)
    return orden[max(1, math.ceil(p / 100 * len(orden))) - 1]


def _redondo(v):
    return None if v is None else round(v, 3)


def resumir(muestras, unidad, errores=None):
    """El resumen de una métrica. `errores` es {categoría: veces}: no entran en los percentiles."""
    if not unidad:
        raise ValueError("falta la unidad")
    for v in muestras:
        if not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            raise ValueError("una muestra tiene que ser un número finito y no negativo")
    errores = dict(errores or {})
    n = len(muestras)
    r = {"unidad": unidad, "n_intentado": n + sum(errores.values()), "n_exitoso": n, "errores": errores,
         "metodo_percentil": METODO}
    for p, minimo in MINIMO.items():
        r[f"p{p}"] = _redondo(percentil(muestras, p)) if n >= minimo else None
    r["min"] = _redondo(min(muestras)) if n else None
    r["max"] = _redondo(max(muestras)) if n else None
    r["iqr"] = _redondo(percentil(muestras, 75) - percentil(muestras, 25)) if n >= 4 else None
    r["muestras"] = [_redondo(v) for v in muestras]
    return r


def no_disponible(unidad, motivo):
    return {"unidad": unidad, "valor": None, "motivo": motivo}


def categoria(excepcion):
    """Solo el tipo: el texto de una excepción puede llevar datos."""
    if isinstance(excepcion, (TimeoutError, subprocess.TimeoutExpired)):
        return "timeout"
    return type(excepcion).__name__


def medir(accion, n, calentamiento=0, preparar=None):
    """Ejecuta accion() y da {pared, cpu} en ms. `preparar` queda fuera del cronómetro; un fallo se cuenta."""
    pared, cpu, errores = [], [], {}
    for i in range(-calentamiento, n):
        if preparar:
            preparar()
        antes_cpu, antes = time.process_time(), time.perf_counter()
        try:
            accion()
        except Exception as e:  # noqa: BLE001
            if i >= 0:
                errores[categoria(e)] = errores.get(categoria(e), 0) + 1
            continue
        despues, despues_cpu = time.perf_counter(), time.process_time()
        if i >= 0:
            pared.append((despues - antes) * 1000)
            cpu.append((despues_cpu - antes_cpu) * 1000)
    return {"pared": resumir(pared, "ms", errores), "cpu": resumir(cpu, "ms", errores)}


# ------------------------------------------------------------------ memoria y entorno
class _Memoria(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong), *[(n, ctypes.c_size_t) for n in (
        "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
        "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]]


def memoria(pid=None):
    """{rss, pico} en bytes de un proceso (por defecto, este), o None si el sistema no lo da."""
    if os.name != "nt":
        return None
    nucleo, psapi = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
    nucleo.OpenProcess.restype = ctypes.c_void_p
    nucleo.GetCurrentProcess.restype = ctypes.c_void_p
    manejador = nucleo.GetCurrentProcess() if pid is None else nucleo.OpenProcess(0x1000 | 0x10, False, pid)
    if not manejador:
        return None
    datos = _Memoria(cb=ctypes.sizeof(_Memoria))
    bien = psapi.GetProcessMemoryInfo(ctypes.c_void_p(manejador), ctypes.byref(datos), datos.cb)
    if pid is not None:
        nucleo.CloseHandle(ctypes.c_void_p(manejador))
    return {"rss": datos.WorkingSetSize, "pico": datos.PeakWorkingSetSize} if bien else None


def cpu_de(pid):
    """Milisegundos de CPU que lleva gastados un proceso, o None."""
    if os.name != "nt" or not pid:
        return None
    nucleo = ctypes.WinDLL("kernel32")
    nucleo.OpenProcess.restype = ctypes.c_void_p
    manejador = nucleo.OpenProcess(0x1000, False, pid)
    if not manejador:
        return None
    t = [ctypes.c_ulonglong() for _ in range(4)]
    bien = nucleo.GetProcessTimes(ctypes.c_void_p(manejador), *(ctypes.byref(x) for x in t))
    nucleo.CloseHandle(ctypes.c_void_p(manejador))
    return (t[2].value + t[3].value) / 10000 if bien else None


def memoria_libre():
    if os.name != "nt":
        return None

    class Estado(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    *[(n, ctypes.c_ulonglong) for n in ("total", "libre", "a", "b", "c", "d", "e")]]

    estado = Estado(dwLength=ctypes.sizeof(Estado))
    ctypes.WinDLL("kernel32").GlobalMemoryStatusEx(ctypes.byref(estado))
    return {"total": estado.total, "libre": estado.libre}


def cpu_ocupada(segundos=1.0):
    """Porcentaje de CPU del equipo en uso durante un momento: dice si hay otros programas trabajando."""
    if os.name != "nt":
        return None

    def tiempos():
        libre, nucleo, usuario = (ctypes.c_ulonglong() for _ in range(3))
        ctypes.WinDLL("kernel32").GetSystemTimes(ctypes.byref(libre), ctypes.byref(nucleo), ctypes.byref(usuario))
        return libre.value, nucleo.value + usuario.value  # el tiempo de núcleo ya incluye el libre

    a = tiempos()
    time.sleep(segundos)
    b = tiempos()
    total = b[1] - a[1]
    return round(100 * (1 - (b[0] - a[0]) / total), 1) if total else None


def _git(*args):
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def entorno():
    """Lo que hace falta para saber si dos medidas se pueden comparar. Sin nombre del equipo ni del usuario."""
    m = memoria_libre()
    return {"sistema": f"{platform.system()} {platform.version()}", "procesador": platform.processor(),
            "logicos": os.cpu_count(), "python": platform.python_version(),
            "ram_total_bytes": m and m["total"], "ram_libre_bytes": m and m["libre"],
            "cpu_ocupada_pct_al_empezar": cpu_ocupada()}


# ------------------------------------------------------------------ evidencia
def _prohibidos():
    vedados = ["postgresql://", "sin-clave", str(RAIZ), str(RAIZ).replace("\\", "/"), str(Path.home()),
               str(Path.home()).replace("\\", "/")]
    for nombre in (platform.node(), getpass.getuser()):
        if len(nombre) >= 4:
            vedados.append(nombre)
    return [v.lower() for v in vedados]


def comprobar_privacidad(texto):
    bajo = texto.lower().replace("\\\\", "\\")
    for v in _prohibidos():
        if v in bajo:
            raise ValueError("la evidencia contiene una cadena de conexión, una ruta o un nombre del equipo")


# ------------------------------------------------------------------ procedencia (P27)
# El medidor es el conjunto de ficheros que decide cómo se mide; solo sus cambios se pueden autorizar y huellar.
MEDIDOR = ("backend/tests/performance/auditoria", "frontend/tests/lib", "frontend/tests/performance",
           "frontend/tests/fixtures")


class ProcedenciaError(Exception):
    """Se pidió una medición reproducible y el árbol no lo permite."""


def _en_medidor(ruta):
    return any(ruta == c or ruta.startswith(c + "/") for c in MEDIDOR)


def huella_medidor(raiz=None):
    """sha256 del contenido (con sus rutas relativas) de los ficheros del medidor; nada fuera de MEDIDOR."""
    raiz = Path(raiz or RAIZ)
    resumen = hashlib.sha256()
    for carpeta in MEDIDOR:
        for f in sorted((raiz / carpeta).rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                resumen.update(f.relative_to(raiz).as_posix().encode() + b"\0" + f.read_bytes() + b"\0")
    return resumen.hexdigest()


def sanear_comando(argv, raiz=None):
    """El comando sin rutas del equipo: la ruta del proyecto y la del usuario se sustituyen."""
    r = str(raiz or RAIZ)
    fuera = {r: "<proyecto>", r.replace("\\", "/"): "<proyecto>", str(Path.home()): "<usuario>",
             str(Path.home()).replace("\\", "/"): "<usuario>"}
    limpio = []
    for a in argv:
        for ruta, marca in sorted(fuera.items(), key=lambda x: -len(x[0])):
            a = a.replace(ruta, marca)
        limpio.append(a)
    return limpio


def procedencia(git=None, huella=None, argv=None, exigir=False):
    """Quién y con qué se midió. Reproducible solo con commit identificable y árbol limpio, o con los cambios
    únicamente en el medidor y huellados. `exigir` lanza ProcedenciaError si no es reproducible."""
    git = git or _git
    estado = git("status", "--porcelain", "--untracked-files=all")
    sucios = [] if not estado else [linea[3:].strip().strip('"').split(" -> ")[-1] for linea in estado.splitlines()]
    ajenos = [f for f in sucios if not _en_medidor(f)]
    sha = git("rev-parse", "HEAD")
    huella_actual = huella if huella is not None else huella_medidor()
    reproducible = bool(sha) and not ajenos
    datos = {"commit": sha, "medidor_sha256": huella_actual, "arbol_limpio": not sucios,
             "cambios_en_medidor": sorted(f for f in sucios if _en_medidor(f)),
             "ficheros_ajenos_modificados": len(ajenos), "reproducible": reproducible,
             "producto": git("merge-base", "HEAD", "origin/main"),
             "comando": sanear_comando(sys.argv if argv is None else argv)}
    if exigir and not reproducible:
        raise ProcedenciaError("sin commit identificable" if not sha else "hay cambios fuera del medidor")
    return datos


class Ejecucion:
    """Una ejecución (run) con sus escenarios."""

    def __init__(self, capa, exigir_reproducible=False, **configuracion):
        self.datos = {"schema_version": FORMATO, "run_id": secrets.token_hex(6), "capa": capa,
                      "fecha": datetime.now().astimezone().isoformat(timespec="seconds"),
                      "commit": _git("rev-parse", "--short", "HEAD"),
                      "producto": _git("merge-base", "HEAD", "origin/main"),
                      "procedencia": procedencia(exigir=exigir_reproducible),
                      "entorno": entorno(), "configuracion": configuracion, "escenarios": []}

    def escenario(self, scenario_id, metricas, **condiciones):
        if any(e["scenario_id"] == scenario_id for e in self.datos["escenarios"]):
            raise ValueError(f"escenario repetido: {scenario_id}")
        self.datos["escenarios"].append({"scenario_id": scenario_id, "condiciones": condiciones, "metricas": metricas})

    def guardar(self, ruta):
        texto = json.dumps(self.datos, ensure_ascii=False, indent=1) + "\n"
        comprobar_privacidad(texto)
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        Path(ruta).write_text(texto, encoding="utf-8", newline="\n")


_IGUALES = ("sistema", "procesador", "logicos", "python")


def comparar(a, b, scenario_id, metrica="pared", estadistico="p50"):
    """La diferencia de una métrica entre dos ejecuciones, solo si las condiciones son las mismas."""
    motivos = [f"distinto {k}" for k in _IGUALES if a["entorno"].get(k) != b["entorno"].get(k)]
    if a["capa"] != b["capa"]:
        motivos.append("distinta capa")
    pa, pb = a.get("procedencia"), b.get("procedencia")
    if not pa or not pb:
        motivos.append("sin procedencia en alguna de las dos")
    else:
        if not (pa["reproducible"] and pb["reproducible"]):
            motivos.append("alguna no es reproducible")
        if pa["medidor_sha256"] != pb["medidor_sha256"]:
            motivos.append("distinto medidor")
    if a["configuracion"] != b["configuracion"]:
        motivos.append("distinta configuración")
    ea, eb = (next((e for e in x["escenarios"] if e["scenario_id"] == scenario_id), None) for x in (a, b))
    if not ea or not eb:
        motivos.append("el escenario no está en las dos")
    elif ea["condiciones"] != eb["condiciones"]:
        motivos.append("distintas condiciones del escenario")
    if motivos:
        return {"scenario_id": scenario_id, "comparable": False, "motivos": motivos}
    va, vb = ea["metricas"][metrica][estadistico], eb["metricas"][metrica][estadistico]
    if va is None or vb is None:
        return {"scenario_id": scenario_id, "comparable": False, "motivos": [f"sin {estadistico}"]}
    return {"scenario_id": scenario_id, "comparable": True, "metrica": metrica, "estadistico": estadistico,
            "base": va, "nuevo": vb, "diferencia": _redondo(vb - va),
            "relativa": _redondo((vb - va) / va) if va else None}
