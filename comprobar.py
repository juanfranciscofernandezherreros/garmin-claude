"""Comprobaciones automáticas del proyecto (spec 0005).

Uso:
  python comprobar.py dashboard [ruta_html]    comprueba dashboard.html (o la ruta dada)
  python comprobar.py specs [carpeta_specs]    comprueba las specs cerradas de specs/ (o la carpeta dada)

Sale con código 1 si alguna comprobación falla. No imprime datos del dashboard, solo los motivos de error.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _informe(titulo, errores, avisos=()):
    for a in avisos:
        print(f"  AVISO  {a}")
    for e in errores:
        print(f"  ERROR  {e}")
    print(f"{titulo}: {'OK' if not errores else f'{len(errores)} error(es)'}")
    return 1 if errores else 0


# ----------------------------------------------------------------------------- dashboard

def _node_check(codigo, nombre, node):
    """Pasa `codigo` por `node --check`. Devuelve el mensaje de error o None."""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / f"{nombre}.js"
        f.write_text(codigo, encoding="utf-8")
        r = subprocess.run([node, "--check", str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode == 0:
        return None
    lineas = [l.strip() for l in r.stderr.splitlines() if l.strip()]
    motivo = next((l for l in lineas if "Error" in l), lineas[-1] if lineas else "error desconocido")
    donde = next((l for l in lineas if l.endswith(".js") or re.search(r"\.js:\d+", l)), "")
    num = re.search(r"\.js:(\d+)", donde)
    return motivo + (f" (línea {num.group(1)})" if num else "")


def dashboard(ruta=None):
    ruta = Path(ruta) if ruta else ROOT / "dashboard.html"
    print(f"Comprobando {ruta.name}")
    if not ruta.exists():
        return _informe("dashboard", [f"no existe {ruta}"])
    html = ruta.read_text(encoding="utf-8")
    errores, avisos = [], []

    bloques = re.findall(r"<script([^>]*)>(.*?)</script>", html, re.S)
    codigo = [b for attrs, b in bloques if "application/json" not in attrs and "src=" not in attrs]
    datos = [(attrs, b) for attrs, b in bloques if "application/json" in attrs]

    # 1. Datos incrustados: JSON válido
    for attrs, b in datos:
        m = re.search(r'id="([^"]+)"', attrs)
        try:
            json.loads(b)
        except json.JSONDecodeError as e:
            errores.append(f"los datos #{m.group(1) if m else '?'} no son JSON válido: {e.msg} (posición {e.pos})")

    # 2. JavaScript: sintaxis y declaraciones duplicadas. Cada bloque por separado y todos juntos,
    #    porque en el navegador los <script> comparten las declaraciones globales.
    node = shutil.which("node")
    if not node:
        avisos.append("no se encuentra node: se omite la comprobación del JavaScript")
    elif not codigo:
        errores.append("no hay ningún bloque <script> con código")
    else:
        for i, b in enumerate(codigo, 1):
            fallo = _node_check(b, f"bloque{i}", node)
            if fallo:
                errores.append(f"JavaScript del bloque {i} de {len(codigo)}: {fallo}")
        if not errores:
            fallo = _node_check("\n;\n".join(codigo), "todos", node)
            if fallo:
                errores.append(f"JavaScript al unir los {len(codigo)} bloques (choque entre bloques; la línea es del código unido): {fallo}")

    # 3. Pestañas: botón, contenedor y función de pintado en setTab()
    barra = re.search(r'<div[^>]*id="tabs"[^>]*>(.*?)</div>', html, re.S)
    pestanas = re.findall(r'data-t="([^"]+)"', barra.group(1)) if barra else []
    if not pestanas:
        errores.append("no se encuentran las pestañas (#tabs)")
    mapa_m = re.search(r"\(\{([^{}]*)\}\)\[st\.tab\]\(\)", html)
    mapa = dict(re.findall(r"(\w+)\s*:\s*(\w+)", mapa_m.group(1))) if mapa_m else {}
    if pestanas and not mapa:
        errores.append("no se encuentra el mapa de pestañas de setTab()")
    todo_js = "\n".join(codigo)
    for t in pestanas:
        if not re.search(rf'<div[^>]*\bid="{re.escape(t)}"', html):
            errores.append(f"la pestaña «{t}» no tiene contenedor <div id=\"{t}\">")
        if mapa:
            fn = mapa.get(t)
            if not fn:
                errores.append(f"la pestaña «{t}» no está en el mapa de setTab()")
            elif not re.search(rf"function\s+{re.escape(fn)}\s*\(|\b(?:const|let|var)\s+{re.escape(fn)}\s*=", todo_js):
                errores.append(f"la pestaña «{t}» usa {fn}(), que no está definida")
    if pestanas:
        print(f"  {len(pestanas)} pestañas: {', '.join(pestanas)}")
    print(f"  {len(codigo)} bloques de código y {len(datos)} de datos")
    return _informe("dashboard", errores, avisos)


# ----------------------------------------------------------------------------- specs

def _filas(texto, prefijo):
    """Filas de una tabla markdown cuya primera celda empieza por `prefijo` (T1, B2...)."""
    out = []
    for l in texto.splitlines():
        if re.match(rf"\|\s*{prefijo}\d+\s*\|", l):
            out.append([c.strip() for c in l.strip().strip("|").split("|")])
    return out


def _cabecera(texto):
    for l in texto.splitlines():
        if l.startswith("| #"):
            return [c.strip() for c in l.strip().strip("|").split("|")]
    return []


def specs(carpeta=None):
    carpeta = Path(carpeta) if carpeta else ROOT / "specs"
    print(f"Comprobando specs en {carpeta.name}/")
    errores, avisos = [], []
    dirs = sorted(d for d in carpeta.iterdir() if d.is_dir() and re.match(r"\d{4}-", d.name))
    backlogs = {d.name[:4]: d / "backlog.md" for d in dirs}
    cerradas = 0
    for d in dirs:
        spec, tareas, backlog = d / "spec.md", d / "tareas.md", d / "backlog.md"
        faltan = [f.name for f in (spec, tareas, backlog) if not f.exists()]
        if faltan:
            errores.append(f"{d.name}: faltan {', '.join(faltan)}")
            continue
        s = spec.read_text(encoding="utf-8")
        m = re.search(r"\*\*Estado:\*\*\s*(.+)", s)
        estado = m.group(1).strip() if m else ""
        if not estado.startswith("cerrada"):
            continue
        cerradas += 1
        sin_marcar = re.findall(r"^- \[ \] (CA[\w-]*)", s, re.M)
        if sin_marcar:
            errores.append(f"{d.name}: cerrada con criterios sin marcar: {', '.join(sin_marcar)}")
        t = tareas.read_text(encoding="utf-8")
        cab = _cabecera(t)
        i_bl = cab.index("Backlog") if "Backlog" in cab else None
        for fila in _filas(t, "T"):
            if fila[-1] != "hecha":
                errores.append(f"{d.name}: cerrada con la tarea {fila[0]} en «{fila[-1]}»")
            if i_bl is not None and fila[-1] == "hecha":
                ref = re.match(r"(\d{4})/(B\d+)", fila[i_bl])
                if ref:
                    origen = backlogs.get(ref.group(1))
                    filas_b = {f[0]: f[-1] for f in _filas(origen.read_text(encoding="utf-8"), "B")} if origen and origen.exists() else {}
                    est = filas_b.get(ref.group(2))
                    if est is None:
                        errores.append(f"{d.name}: la tarea {fila[0]} resuelve {fila[i_bl]}, que no existe")
                    elif not est.startswith("hecho"):
                        errores.append(f"{d.name}: la tarea {fila[0]} está hecha pero {fila[i_bl]} sigue en «{est}»")
        if "## Revisión al cierre" not in backlog.read_text(encoding="utf-8"):
            errores.append(f"{d.name}: cerrada sin «Revisión al cierre» en backlog.md")
    print(f"  {len(dirs)} specs, {cerradas} cerradas comprobadas")
    return _informe("specs", errores, avisos)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    modos = {"dashboard": dashboard, "specs": specs}
    if len(sys.argv) < 2 or sys.argv[1] not in modos:
        sys.exit(__doc__)
    sys.exit(modos[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else None))
