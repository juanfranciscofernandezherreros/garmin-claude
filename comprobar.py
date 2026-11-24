"""Comprobaciones automáticas del proyecto (specs 0005 y 0010).

Uso:
  python comprobar.py dashboard [ruta_html]    comprueba dashboard.html (o la ruta dada)
  python comprobar.py specs [carpeta_specs]    comprueba las specs cerradas de specs/ (o la carpeta dada)
  python comprobar.py plan [ruta_plan]         comprueba el formato de plan.json (o la ruta dada)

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


# ----------------------------------------------------------------------------- plan.json (spec 0010)

# Variantes de clase funcional (`fv`). Se usan en `dayPlan()` y `steps()` de build_dashboard.py.
VARIANTES_FV = {"full", "soft", "up", "gap", "strong19"}
CAMPOS_DIA = {"t", "label", "km", "w", "st", "fv", "nota"}
CAMPOS_CARRERA = ("fecha", "nombre", "distancia", "provisional")


def _tipos_de_dia(codigo):
    """Tipos de día válidos: las claves del mapa de colores COL del dashboard (una sola fuente)."""
    m = re.search(r"const COL=\{([^}]*)\}", codigo.read_text(encoding="utf-8"))
    return set(re.findall(r"(\w+)\s*:", m.group(1))) if m else set()


def _fecha(v):
    from datetime import date
    if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d\d-\d\d", v):
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _pasos(v):
    return isinstance(v, list) and all(isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) for x in p) for p in v)


def _claves_de_textos(codigo):
    """Claves de textos.sesiones que usa el dashboard: cada «TS.nombre» del código (spec 0013)."""
    return set(re.findall(r"(?<![\w$])TS\.(\w+)", codigo.read_text(encoding="utf-8")))


def _textos(tx, codigo, errores):
    """Forma de plan.json → textos y claves que necesita el código (spec 0013)."""
    if not isinstance(tx, dict):
        errores.append("textos: debe ser un objeto"); return
    for k in ("fuerza_casa", "gimnasio", "carreras", "zara_km", "sesiones"):
        if k not in tx: errores.append(f"textos: falta «{k}»")
    if "fuerza_casa" in tx and not _pasos(tx["fuerza_casa"]):
        errores.append("textos.fuerza_casa: debe ser una lista de [ejercicio, series]")
    g = tx.get("gimnasio")
    if isinstance(g, dict):
        for r in ("A", "B", "L"):
            if r not in g: errores.append(f"textos.gimnasio: falta la rutina «{r}»")
            elif not _pasos(g[r]): errores.append(f"textos.gimnasio.{r}: debe ser una lista de [ejercicio, series]")
    elif "gimnasio" in tx:
        errores.append("textos.gimnasio: debe ser un objeto con las rutinas A, B y L")
    c = tx.get("carreras")
    if isinstance(c, dict):
        for k, v in c.items():
            if not _pasos(v): errores.append(f"textos.carreras.{k}: debe ser una lista de [título, texto]")
    elif "carreras" in tx:
        errores.append("textos.carreras: debe ser un objeto {nombre de carrera: pasos}")
    z = tx.get("zara_km")
    if "zara_km" in tx and not (isinstance(z, list) and all(isinstance(x, list) and len(x) == 3 and all(isinstance(y, str) for y in x) for x in z)):
        errores.append("textos.zara_km: debe ser una lista de [ritmo, acumulado, tramo]")
    s = tx.get("sesiones")
    if isinstance(s, dict):
        for k, v in s.items():
            if not _pasos(v): errores.append(f"textos.sesiones.{k}: debe ser una lista de [título, texto]")
        usadas = _claves_de_textos(codigo)
        if not usadas:
            errores.append(f"no se encuentra ningún TS.nombre en {codigo.name}: no se pueden comprobar las sesiones")
        for k in sorted(usadas - set(s)):
            errores.append(f"textos.sesiones: falta «{k}», que usa el dashboard (la ficha de ese día saldría vacía)")
    elif "sesiones" in tx:
        errores.append("textos.sesiones: debe ser un objeto {nombre: pasos}")


def plan(ruta=None, codigo=None):
    from datetime import timedelta
    ruta = Path(ruta) if ruta else ROOT / "plan.json"
    codigo = Path(codigo) if codigo else ROOT / "build_dashboard.py"
    print(f"Comprobando {ruta.name}")
    errores, avisos = [], []
    try:
        p = json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return _informe("plan", [f"no existe {ruta}"])
    except json.JSONDecodeError as e:
        return _informe("plan", [f"no es JSON válido: {e.msg} (línea {e.lineno}, columna {e.colno})"])
    falta = [k for k in ("carreras", "semanas", "detalle", "dias", "textos") if k not in p]
    if falta:
        return _informe("plan", [f"faltan secciones: {', '.join(falta)}"])
    tipos = _tipos_de_dia(codigo)
    if not tipos:
        errores.append(f"no se encuentra el mapa COL en {codigo.name}: no se pueden comprobar los tipos de día")

    # carreras: {fecha, nombre, distancia, provisional} (objetos desde la spec 0014)
    for i, c in enumerate(p["carreras"]):
        sitio = f"carreras[{i}]"
        if not isinstance(c, dict):
            errores.append(f"{sitio}: debe ser un objeto {{{', '.join(CAMPOS_CARRERA)}}}"
                           + (" (está en el formato antiguo de lista)" if isinstance(c, list) else "")); continue
        falta = [k for k in CAMPOS_CARRERA if k not in c]
        if falta: errores.append(f"{sitio}: falta {', '.join(falta)}")
        if "fecha" in c and not _fecha(c["fecha"]): errores.append(f"{sitio}: «fecha» no válida «{c['fecha']}»")
        if "nombre" in c and (not isinstance(c["nombre"], str) or not c["nombre"].strip()): errores.append(f"{sitio}: «nombre» vacío")
        if "distancia" in c and not isinstance(c["distancia"], str): errores.append(f"{sitio}: «distancia» debe ser texto (p. ej. \"10K\")")
        if "provisional" in c and (c["provisional"] not in (0, 1) or isinstance(c["provisional"], bool)):
            errores.append(f"{sitio}: «provisional» debe ser 0 o 1, no «{c['provisional']}»")
        raros = set(c) - set(CAMPOS_CARRERA)
        if raros: avisos.append(f"{sitio}: campo desconocido {', '.join(sorted(raros))} (¿errata?); se ignora")

    # semanas: {n, lunes, fase, km, larga, clave, cuestas, carrera} (objetos desde la spec 0014)
    tipos_sem = {"n": lambda v: isinstance(v, int) and not isinstance(v, bool), "lunes": lambda v: _fecha(v) is not None,
                 "fase": lambda v: isinstance(v, str), "km": _num, "larga": _num,
                 "clave": lambda v: isinstance(v, str), "cuestas": lambda v: isinstance(v, str),
                 "carrera": lambda v: isinstance(v, str)}
    semanas, lunes_previo, num_previo = {}, None, None
    for i, s in enumerate(p["semanas"]):
        sitio = f"semanas[{i}]"
        if not isinstance(s, dict):
            errores.append(f"{sitio}: debe ser un objeto {{{', '.join(tipos_sem)}}}"
                           + (" (está en el formato antiguo de lista)" if isinstance(s, list) else ""))
            # Se da por ocupado su número para no arrastrar el error a las semanas siguientes
            lunes_previo = None; num_previo = 0 if num_previo is None else num_previo + 1; continue
        falta = [k for k in tipos_sem if k not in s]
        if falta: errores.append(f"{sitio}: falta {', '.join(falta)}")
        for nombre, ok in tipos_sem.items():
            if nombre in s and not ok(s[nombre]): errores.append(f"{sitio}: «{nombre}» no válido: {json.dumps(s[nombre], ensure_ascii=False)}")
        raros = set(s) - set(tipos_sem)
        if raros: avisos.append(f"{sitio}: campo desconocido {', '.join(sorted(raros))} (¿errata?); se ignora")
        n = s.get("n")
        if isinstance(n, int) and not isinstance(n, bool):
            # Se compara con la semana anterior (no con la posición), para que un hueco se informe una sola vez
            esperado = 0 if num_previo is None else num_previo + 1
            if n != esperado:
                errores.append(f"{sitio}: el número de semana «n» debería ser {esperado} (son consecutivos desde 0), no {n}")
            semanas[n] = s; num_previo = n
        f = _fecha(s.get("lunes"))
        if f:
            if f.weekday() != 0: errores.append(f"{sitio}: «lunes» {s['lunes']} no cae en lunes")
            if lunes_previo and f - lunes_previo != timedelta(days=7):
                errores.append(f"{sitio}: «lunes» {s['lunes']} no va 7 días después de la semana anterior")
        lunes_previo = f

    # detalle: {"nº": [[paso, texto], ...]}
    for k, v in p["detalle"].items():
        if not (isinstance(k, str) and k.isdigit() and int(k) in semanas):
            errores.append(f"detalle.{k}: no hay ninguna semana con ese número")
        if not _pasos(v):
            errores.append(f"detalle.{k}: los pasos deben ser una lista de [texto, texto]")

    # dias: {"AAAA-MM-DD": {t, label, km, w, st, fv, nota}}
    lunes = [_fecha(s["lunes"]) for s in semanas.values() if _fecha(s.get("lunes"))]
    desde, hasta = (min(lunes), max(lunes) + timedelta(days=6)) if lunes else (None, None)
    for k, d in p["dias"].items():
        sitio = f"dias.{k}"
        f = _fecha(k)
        if not f:
            errores.append(f"{sitio}: fecha no válida o imposible")
        elif desde and not (desde <= f <= hasta):
            avisos.append(f"{sitio}: fecha fuera del plan ({desde} a {hasta}); no se verá en el calendario")
        if not isinstance(d, dict):
            errores.append(f"{sitio}: debe ser un objeto {{\"t\": …, \"label\": …}}"); continue
        if tipos and d.get("t") not in tipos:
            errores.append(f"{sitio}: tipo de día «{d.get('t')}» desconocido (válidos: {', '.join(sorted(tipos))})")
        if not isinstance(d.get("label"), str) or not d.get("label", "").strip():
            errores.append(f"{sitio}: falta «label» o está vacío")
        if "km" in d and not _num(d["km"]):
            errores.append(f"{sitio}: «km» debe ser un número, no {json.dumps(d['km'], ensure_ascii=False)}")
        if "w" in d and (not isinstance(d["w"], int) or isinstance(d["w"], bool) or d["w"] not in semanas):
            errores.append(f"{sitio}: «w» debe ser el número de una semana del plan, no {json.dumps(d['w'], ensure_ascii=False)}")
        if "st" in d and not _pasos(d["st"]):
            errores.append(f"{sitio}: «st» debe ser una lista de [título, texto]")
        if "fv" in d and d["fv"] not in VARIANTES_FV:
            errores.append(f"{sitio}: variante «fv» desconocida «{d['fv']}» (válidas: {', '.join(sorted(VARIANTES_FV))})")
        if "nota" in d and not isinstance(d["nota"], str):
            errores.append(f"{sitio}: «nota» debe ser texto")
        raros = set(d) - CAMPOS_DIA
        if raros:
            avisos.append(f"{sitio}: campo desconocido {', '.join(sorted(raros))} (¿errata?); se ignora")
    _textos(p["textos"], codigo, errores)
    print(f"  {len(p['carreras'])} carreras, {len(semanas)} semanas, {len(p['detalle'])} detalles, {len(p['dias'])} días, "
          f"{len(p['textos'].get('sesiones', {})) if isinstance(p['textos'], dict) else 0} textos de sesión")
    return _informe("plan", errores, avisos)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    modos = {"dashboard": dashboard, "specs": specs, "plan": plan}
    if len(sys.argv) < 2 or sys.argv[1] not in modos:
        sys.exit(__doc__)
    sys.exit(modos[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else None))
