"""Comprobaciones automáticas del proyecto (specs 0005, 0010, 0016, 0020, 0023, 0032, 0033, 0058, 0059 y 0081).

Uso:
  python comprobar.py dashboard [ruta_html]    comprueba dashboard.html (o la ruta dada)
  python comprobar.py specs [carpeta_specs]    comprueba las specs cerradas de specs/ (o la carpeta dada)
  python comprobar.py plan [ruta_plan]         comprueba el formato del plan de la base local (o de un JSON dado)
  python comprobar.py reglas                    comprueba que cada .py y .bat está en su regla y que ninguna regla coge .venv
  python comprobar.py entrenamientos [actualizar]  ejecuta los scripts de entrenamientos con un Garmin falso y compara huellas
  python comprobar.py docs [ruta_html]         comprueba que docs/ingenieria-inversa.html está al día con el código
  python comprobar.py navegador [ruta_html]    abre dashboard.html en Edge o Chrome sin ventana y pulsa cada pestaña
  python comprobar.py apk [ruta_html]          comprueba que apk/www/index.html es el dashboard actual + cordova.js (spec 0032)
  python comprobar.py android [ruta_json]      comprueba datos.json de la app nativa en Kotlin (spec 0033)
  python comprobar.py servidor                 prueba las defensas de la API y de sincronizar sin llamar a Garmin (specs 0058 y 0091)
  python comprobar.py connectiq [carpeta]      comprueba la app del reloj: estructura, manifiesto y datos fuera de git (spec 0059)
  python comprobar.py git [carpeta]            comprueba la política de Git: hooks activos, rama, commits y etiquetas (spec 0080)
  python comprobar.py comparar                 prueba la lógica de comparar entrenamientos (ui/comparar.js) con Node (spec 0081)
  python comprobar.py transferencia [handoff]  valida un handoff.md entre agentes contra la copia y la rama activas (spec 0084)
  python comprobar.py ci                       la matriz de CI: obligatorias en OK, ERROR u OMITIDA y resumen (spec 0085)
  python comprobar.py auditoria <audit.md> [commit]  valida un informe de auditoría y si permite integrar (spec 0086)
  python comprobar.py topologia [carpeta]      comprueba la separación entre backend/ y frontend/ (spec 0089)

Sale con código 1 si alguna comprobación falla. No imprime datos del dashboard, solo los motivos de error.
"""
import json
import os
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


SNAPSHOT_DASHBOARD = '<script type="application/json" id="garmin-snapshot">'


def _dashboard_react(html):
    """La página de React con el snapshot dentro (spec 0093). Las pestañas se miran en el navegador."""
    errores, avisos = [], []
    bloques = re.findall(r"<script([^>]*)>(.*?)</script>", html, re.S)
    codigo = [b for attrs, b in bloques if "application/json" not in attrs and "src=" not in attrs]
    datos = [b for attrs, b in bloques if 'id="garmin-snapshot"' in attrs]
    try:
        snapshot = json.loads(datos[0]) if len(datos) == 1 else {}
        if not {"dashboard", "vistas"} <= set(snapshot):
            errores.append("tiene que haber un snapshot con «dashboard» y «vistas»")
    except json.JSONDecodeError as e:
        errores.append(f"el snapshot no es JSON válido: {e.msg} (posición {e.pos})")
    node = shutil.which("node")
    if len(codigo) != 1:
        errores.append(f"tiene que haber un bloque de código y hay {len(codigo)}")
    elif not node:
        avisos.append("no se encuentra node: se omite la comprobación del JavaScript")
    elif fallo := _node_check(codigo[0], "pagina", node):
        errores.append(f"JavaScript de la página: {fallo}")
    # Sin conexión: la política de la página prohíbe cualquier petición y no lleva el cliente de la API
    if "connect-src 'none'" not in html:
        errores.append("falta la política de seguridad que impide las conexiones")
    if "/api/v1/" in "".join(codigo):
        errores.append("la página lleva el cliente de la API (/api/v1/): tiene que funcionar sin conexión")
    for m in re.findall(r"<(?:script|link|img|iframe)\b[^<>]*\b(?:src|href)=[\"'](?:https?:)?//[^\"']+",
                        re.sub(r"<script([^>]*)>.*?</script>", r"<script\1></script>", html, flags=re.S), re.I):
        errores.append(f"recurso externo: {m[:80]}")
    print(f"  {len(codigo)} bloque de código y {len(datos)} de datos")
    return _informe("dashboard", errores, avisos)


def dashboard(ruta=None):
    ruta = Path(ruta) if ruta else ROOT / "dashboard.html"
    print(f"Comprobando {ruta.name}")
    if not ruta.exists():
        return _informe("dashboard", [f"no existe {ruta}"])
    html = ruta.read_text(encoding="utf-8")
    if SNAPSHOT_DASHBOARD in html:
        return _dashboard_react(html)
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


FORMATO_SDD = ("spec.md", "tareas.md", "backlog.md")          # specs 0001-0076
FORMATO_SPECKIT = ("spec.md", "plan.md", "tasks.md")          # Spec Kit, desde la spec 0077 (spec 0076)


def _estado_spec(texto):
    """Estado de una spec: «**Estado:** x» (SDD antiguo) o «**Estado**: x» (plantilla de Spec Kit)."""
    m = re.search(r"\*\*Estado(?::\*\*|\*\*:)\s*(.+)", texto)
    return m.group(1).strip() if m else ""


def _pendiente_citado(ref, specs_por_num):
    """Estado del pendiente `NNNN/Bn` (backlog.md de una spec antigua) o `NNNN/Pn` (tabla de spec.md de Spec Kit)."""
    d = specs_por_num.get(ref.group(1))
    if d is None:
        return None
    fichero = d / ("backlog.md" if ref.group(2).startswith("B") else "spec.md")
    if not fichero.exists():
        return None
    return {f[0]: f[-1] for f in _filas(fichero.read_text(encoding="utf-8"), ref.group(2)[0])}.get(ref.group(2))


def _spec_sdd(d, s, specs_por_num, errores):
    """Spec cerrada con el SDD antiguo: criterios, tareas, backlog y «Revisión al cierre»."""
    sin_marcar = re.findall(r"^- \[ \] (CA[\w-]*)", s, re.M)
    if sin_marcar:
        errores.append(f"{d.name}: cerrada con criterios sin marcar: {', '.join(sin_marcar)}")
    t = (d / "tareas.md").read_text(encoding="utf-8")
    cab = _cabecera(t)
    i_bl = cab.index("Backlog") if "Backlog" in cab else None
    for fila in _filas(t, "T"):
        if fila[-1] != "hecha":
            errores.append(f"{d.name}: cerrada con la tarea {fila[0]} en «{fila[-1]}»")
        if i_bl is not None and fila[-1] == "hecha":
            ref = re.match(r"(\d{4})/(B\d+)", fila[i_bl])
            if ref:
                est = _pendiente_citado(ref, specs_por_num)
                if est is None:
                    errores.append(f"{d.name}: la tarea {fila[0]} resuelve {fila[i_bl]}, que no existe")
                elif not est.startswith("hecho"):
                    errores.append(f"{d.name}: la tarea {fila[0]} está hecha pero {fila[i_bl]} sigue en «{est}»")
    if "## Revisión al cierre" not in (d / "backlog.md").read_text(encoding="utf-8"):
        errores.append(f"{d.name}: cerrada sin «Revisión al cierre» en backlog.md")


def _spec_speckit(d, s, specs_por_num, errores):
    """Spec cerrada con Spec Kit (spec 0076): tareas marcadas, nada sin aclarar, cierre registrado y pendientes citados en hecho."""
    t = (d / "tasks.md").read_text(encoding="utf-8")
    sin_hacer = re.findall(r"^\s*- \[ \] (T\d+)", t, re.M)
    if sin_hacer:
        errores.append(f"{d.name}: cerrada con tareas sin [X]: {', '.join(sin_hacer)}")
    for nombre in ("spec.md", "plan.md"):
        if "[NEEDS CLARIFICATION" in (d / nombre).read_text(encoding="utf-8"):
            errores.append(f"{d.name}: cerrada con [NEEDS CLARIFICATION] en {nombre}")
    registro = s.split("## Registro de cambios", 1)
    if len(registro) < 2 or not re.search(r"^- .*cerrada", registro[1], re.M):
        errores.append(f"{d.name}: cerrada sin la línea de cierre en «Registro de cambios de la spec»")
    for linea in re.findall(r"^\s*- \[[xX]\] (T\d+.*)$", t, re.M):
        for ref in re.finditer(r"\b(\d{4})/([BP]\d+)\b", linea):
            est = _pendiente_citado(ref, specs_por_num)
            if est is None:
                errores.append(f"{d.name}: la tarea {linea.split()[0]} resuelve {ref.group(0)}, que no existe")
            elif not est.startswith("hecho"):
                errores.append(f"{d.name}: la tarea {linea.split()[0]} está hecha pero {ref.group(0)} sigue en «{est}»")


def specs(carpeta=None, encadenar=True):
    """encadenar=False (matriz de CI, spec 0085): sin reglas, docs ni git, que la matriz ejecuta aparte."""
    carpeta = Path(carpeta) if carpeta else ROOT / "specs"
    print(f"Comprobando specs en {carpeta.name}/")
    errores, avisos = [], []
    for d in sorted(carpeta.iterdir()):
        if d.is_dir() and re.match(r"\d+-", d.name) and not re.match(r"\d{4}-", d.name):
            errores.append(f"{d.name}: el número de una spec lleva 4 cifras (spec 0076)")
    # Spec Kit numera con 3 cifras de serie: el proyecto lo cambia a 4 (spec 0076) y una actualización podría deshacerlo
    script = carpeta.parent / ".specify" / "scripts" / "powershell" / "create-new-feature.ps1"
    if script.exists() and re.search(r"'\{0:0{1,3}\}'", script.read_text(encoding="utf-8")):
        errores.append("create-new-feature.ps1 numera con menos de 4 cifras: vuelve a poner '{0:0000}' (spec 0076)")
    dirs = sorted(d for d in carpeta.iterdir() if d.is_dir() and re.match(r"\d{4}-", d.name))
    specs_por_num = {d.name[:4]: d for d in dirs}
    cerradas = 0
    for d in dirs:
        if (d / "tasks.md").exists() or (d / "plan.md").exists():
            formato, comprobar_cierre = FORMATO_SPECKIT, _spec_speckit
        else:
            formato, comprobar_cierre = FORMATO_SDD, _spec_sdd
        faltan = [f for f in formato if not (d / f).exists()]
        if faltan:
            # Spec Kit crea los ficheros por fases (spec.md, plan.md, tasks.md): a medio hacer solo hace falta
            # spec.md, y el resto se exige al cerrarla, más abajo (spec 0077, FR-006). Una carpeta con tareas.md o
            # backlog.md es del SDD antiguo y lleva sus tres ficheros siempre.
            antigua = (d / "tareas.md").exists() or (d / "backlog.md").exists()
            if antigua or not (d / "spec.md").exists():
                errores.append(f"{d.name}: faltan {', '.join(faltan)}")
                continue
            formato, comprobar_cierre = FORMATO_SPECKIT, _spec_speckit
        s = (d / "spec.md").read_text(encoding="utf-8")
        if not _estado_spec(s).startswith("cerrada"):
            continue
        if any(not (d / f).exists() for f in formato):
            errores.append(f"{d.name}: cerrada sin {', '.join(f for f in formato if not (d / f).exists())}")
            continue
        cerradas += 1
        comprobar_cierre(d, s, specs_por_num, errores)
    print(f"  {len(dirs)} specs, {cerradas} cerradas comprobadas")
    codigo = _informe("specs", errores, avisos)
    # Al cerrar una spec se revisan también las reglas (spec 0020): un .py o .bat nuevo debe estar en la suya
    if not encadenar or not (carpeta.parent / ".claude" / "rules").exists():
        return codigo
    # …que el HTML de ingeniería inversa siga al día (spec 0023) y que se cumpla la política de Git (spec 0080)
    return max(codigo, reglas(carpeta.parent), docs(carpeta.parent / "docs" / "ingenieria-inversa.html"), git(carpeta.parent))


# ----------------------------------------------------------------------------- plan (specs 0010 y 0040)

# Variantes de clase funcional (`fv`). Se usan en `dayPlan()` y `steps()` de ui/plan.js (spec 0033).
VARIANTES_FV = {"full", "soft", "up", "gap", "strong19"}
CAMPOS_DIA = {"t", "label", "km", "w", "st", "fv", "nota"}
CAMPOS_CARRERA = ("fecha", "nombre", "distancia", "provisional")


def _texto_codigo(codigo):
    """Código que decide qué días y textos usa el dashboard: ui/plan.js (spec 0033)."""
    return codigo.read_text(encoding="utf-8")


def _backend():
    """Deja backend/ en la ruta: el plan se lee y se resuelve con sus módulos (spec 0091)."""
    carpeta = str(ROOT / "backend")
    if carpeta not in sys.path:
        sys.path.insert(0, carpeta)


def _tipos_de_dia(codigo):
    """Tipos de día válidos: las claves del mapa de colores COL del dashboard (una sola fuente)."""
    m = re.search(r"const COL=\{([^}]*)\}", _texto_codigo(codigo))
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


def _claves_de_textos(codigo, prefijo="TS"):
    """Claves de textos que usa el dashboard: cada «TS.nombre» (sesiones, spec 0013) o «TF.nombre» (frases, spec 0019)."""
    return set(re.findall(r"(?<![\w$])" + prefijo + r"\.(\w+)", _texto_codigo(codigo)))


# Los que rellena steps() (spec 0019); manana, miercoles, jueves y sabado son la sesión real de otro día (spec 0056).
# En una sola línea: docs/generar.py la lee de aquí
HUECOS = {"km", "rutina", "lite", "rectas", "m", "porque", "clase", "cuestas", "label", "manana", "miercoles", "jueves", "sabado", "objetivo_media", "ritmo_media", "peso_meta", "peso_limite"}


def _objetivo_y_bloques(tx, errores):
    """Objetivo, bloques, semana tipo y periodos sin déficit (spec 0063)."""
    o = tx.get("objetivo")
    if o is not None:
        if not isinstance(o, dict):
            errores.append("textos.objetivo: debe ser un objeto")
        else:
            if not re.fullmatch(r"[12]:[0-5]\d", str(o.get("media", ""))):
                errores.append("textos.objetivo.media: debe ser horas:minutos")
            if not isinstance(o.get("peso_kg"), (int, float)):
                errores.append("textos.objetivo.peso_kg: debe ser un número")
            for k in ("texto", "revision", "peso_plazo", "peso_ritmo"):
                if not isinstance(o.get(k), str): errores.append(f"textos.objetivo.{k}: debe ser texto")
            if not isinstance(o.get("retiradas"), list) or not all(isinstance(x, str) for x in o["retiradas"]):
                errores.append("textos.objetivo.retiradas: debe ser una lista de nombres")
    if "semana_tipo" in tx and not isinstance(tx["semana_tipo"], str):
        errores.append("textos.semana_tipo: debe ser texto")
    for parte, campo in (("bloques", ("nombre", "texto")), ("sin_deficit", ("motivo",))):
        lista = tx.get(parte)
        if lista is None: continue
        if not isinstance(lista, list):
            errores.append(f"textos.{parte}: debe ser una lista"); continue
        for i, x in enumerate(lista):
            if not (isinstance(x, dict) and _fecha(x.get("desde", "")) and _fecha(x.get("hasta", ""))
                    and all(isinstance(x.get(c), str) for c in campo)):
                errores.append(f"textos.{parte}[{i}]: debe tener desde, hasta (AAAA-MM-DD) y {', '.join(campo)}")


def _articulos(tx, errores):
    """Forma de textos.articulos (spec 0065). La parte es opcional."""
    if "articulos" not in tx:
        return
    if not isinstance(tx["articulos"], list):
        errores.append("textos.articulos: debe ser una lista"); return
    texto = lambda v: isinstance(v, str) and bool(v.strip())
    textos = lambda v: isinstance(v, list) and bool(v) and all(texto(x) for x in v)
    vistos = set()
    for i, a in enumerate(tx["articulos"]):
        sitio = f"textos.articulos[{i}]"
        if not (isinstance(a, dict) and all(texto(a.get(c)) for c in ("id", "titulo", "resumen"))
                and _fecha(a.get("fecha", "")) and isinstance(a.get("bloques"), list) and a["bloques"]):
            errores.append(f"{sitio}: debe tener id, titulo, resumen, fecha (AAAA-MM-DD) y bloques"); continue
        if a["id"] in vistos: errores.append(f"{sitio}: «id» repetido «{a['id']}»")
        vistos.add(a["id"])
        for j, b in enumerate(a["bloques"]):
            tipo = b.get("tipo") if isinstance(b, dict) else None
            if tipo in ("apartado", "parrafo"):
                bien = texto(b.get("texto"))
            elif tipo == "lista":
                bien = textos(b.get("elementos"))
            elif tipo == "tabla":
                cab = b.get("cabecera")
                bien = (textos(cab) and isinstance(b.get("filas"), list) and bool(b["filas"])
                        and all(textos(f) and len(f) == len(cab) for f in b["filas"]))
            elif tipo == "fechas":
                bien = texto(b.get("titulo")) and texto(b.get("buscar")) and ("desde" not in b or bool(_fecha(b["desde"])))
                if bien:
                    try:
                        re.compile(b["buscar"])
                    except re.error:
                        bien = False
            else:
                bien = False
            if not bien: errores.append(f"{sitio}.bloques[{j}]: bloque mal formado (tipo «{tipo}»)")


def coherencia(ruta=None, datos=None):
    """Contradicciones entre pestañas (spec 0063), con coherencia() de ui/plan.js: los mismos días que se ven.

    datos: el PL ya montado por la generación; ruta: un plan en un fichero JSON; sin nada, el de la base local."""
    import shutil
    import subprocess
    print("Comprobando la coherencia entre pestañas")
    if datos is None:
        _backend()
        from app.domain.errors import PlanError
        from app.repositories import training_plan
        try:
            p = json.loads(Path(ruta).read_text(encoding="utf-8")) if ruta else training_plan.leer()
            p = training_plan.resolver(p)
        except (OSError, ValueError, KeyError, PlanError) as e:
            return _informe("coherencia", [f"no se puede leer el plan: {e}"])
        datos = {"races": p["carreras"], "weeks": p["semanas"], "detail": p["detalle"], "dias": p["dias"], "textos": p["textos"]}
    node = shutil.which("node")
    if not node:
        return _informe("coherencia", [], ["sin Node no se puede comprobar"])
    r = subprocess.run([node, str(ROOT / "ui" / "comprobar_coherencia.js")],
                       input=json.dumps({"PL": {k: datos[k] for k in ("races", "weeks", "detail", "dias", "textos")}},
                                        ensure_ascii=False),
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    if r.returncode:
        return _informe("coherencia", [f"la comprobación ha fallado: {r.stderr.strip()[-300:]}"])
    return _informe("coherencia", json.loads(r.stdout))


def comparar(_=None):
    """Pruebas de ui/comparar.js (spec 0081) con ui/comparar_pruebas.js: diferencias, colores, avisos y resumen."""
    print("Comprobando la lógica de comparar entrenamientos")
    node = shutil.which("node")
    if not node:
        return _informe("comparar", [], ["sin Node no se puede comprobar"])
    r = subprocess.run([node, str(ROOT / "ui" / "comparar_pruebas.js")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    if r.returncode:
        return _informe("comparar", [f"las pruebas han fallado: {r.stderr.strip()[-300:]}"])
    res = json.loads(r.stdout)
    print(f"  {res['casos']} casos")
    return _informe("comparar", res["errores"])


def _textos(tx, codigo, errores):
    """Forma de los textos del plan y claves que necesita el código (spec 0013)."""
    if not isinstance(tx, dict):
        errores.append("textos: debe ser un objeto"); return
    for k in ("fuerza_casa", "gimnasio", "carreras", "zara_km", "sesiones", "ritmos", "ritmos_nota", "claves", "frases",
              "objetivo", "bloques", "semana_tipo", "sin_deficit"):
        if k not in tx: errores.append(f"textos: falta «{k}»")
    _objetivo_y_bloques(tx, errores)
    _articulos(tx, errores)
    # Tarjetas fijas de la pestaña Plan (spec 0018)
    if "ritmos" in tx and not _pasos(tx["ritmos"]):
        errores.append("textos.ritmos: debe ser una lista de [nombre, ritmo]")
    if "ritmos_nota" in tx and not isinstance(tx["ritmos_nota"], str):
        errores.append("textos.ritmos_nota: debe ser texto")
    if "claves" in tx and not _pasos(tx["claves"]):
        errores.append("textos.claves: debe ser una lista de [título, texto]")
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
    # Frases y huecos de las plantillas (spec 0019)
    fr = tx.get("frases")
    if isinstance(fr, dict):
        for k, v in fr.items():
            if not isinstance(v, str): errores.append(f"textos.frases.{k}: debe ser texto")
        for k in sorted(_claves_de_textos(codigo, "TF") - set(fr)):
            errores.append(f"textos.frases: falta «{k}», que usa el dashboard")
    elif "frases" in tx:
        errores.append("textos.frases: debe ser un objeto {nombre: texto}")
    textos_con_huecos = [(f"textos.sesiones.{k}", b) for k, ps in (s.items() if isinstance(s, dict) else []) if _pasos(ps) for _, b in ps]
    textos_con_huecos += [(f"textos.frases.{k}", v) for k, v in (fr.items() if isinstance(fr, dict) else []) if isinstance(v, str)]
    for sitio, texto in textos_con_huecos:
        for h in sorted(set(re.findall(r"\{(\w+)\}", texto)) - HUECOS):
            errores.append(f"{sitio}: hueco desconocido «{{{h}}}» (válidos: {', '.join(sorted(HUECOS))})")


def plan(ruta=None, codigo=None, datos=None):
    """Valida el plan: el que se le pasa en datos, el de un fichero JSON (ruta) o, si no, el de la base local."""
    from datetime import timedelta
    codigo = Path(codigo) if codigo else ROOT / "ui" / "plan.js"
    print(f"Comprobando {Path(ruta).name if ruta else 'el plan'}")
    errores, avisos = [], []
    if datos is not None:
        p = datos
    elif ruta:
        try:
            p = json.loads(Path(ruta).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return _informe("plan", [f"no existe {ruta}"])
        except json.JSONDecodeError as e:
            return _informe("plan", [f"no es JSON válido: {e.msg} (línea {e.lineno}, columna {e.colno})"])
    else:
        _backend()
        from app.domain.errors import PlanError
        from app.repositories import training_plan
        try:
            p = training_plan.leer()
        except PlanError as e:
            return _informe("plan", [str(e)])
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
        # «calidad» (spec 0048): km de la sesión del miércoles; opcional
        if "calidad" in s and not _num(s["calidad"]): errores.append(f"{sitio}: «calidad» debe ser un número")
        raros = set(s) - set(tipos_sem) - {"calidad"}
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


# ----------------------------------------------------------------------------- navegador (spec 0016)

NAVEGADORES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def _buscar_navegador():
    """Edge o Chrome. COMPROBAR_NAVEGADOR permite fijar la ruta (o «ninguno» para probar el caso sin navegador)."""
    import os
    fijado = os.environ.get("COMPROBAR_NAVEGADOR")
    if fijado:
        return None if fijado == "ninguno" else (fijado if Path(fijado).exists() else None)
    for c in NAVEGADORES:
        if Path(c).exists():
            return c
    for n in ("msedge", "chrome", "google-chrome", "chromium"):
        if shutil.which(n):
            return shutil.which(n)
    return None


def _cerrar(proc):
    """Cierra el navegador y todos sus procesos hijos, haya ido bien o mal."""
    if proc.poll() is None:
        try:
            proc.wait(timeout=5)  # el script ya pide Browser.close: normalmente sale solo
        except subprocess.TimeoutExpired:
            pass
    if proc.poll() is None:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        else:
            proc.kill()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass


def navegador(ruta=None):
    import os, socket, time, urllib.request
    ruta = Path(ruta).resolve() if ruta else ROOT / "dashboard.html"
    print(f"Comprobando {ruta.name} en un navegador sin ventana")
    if not ruta.exists():
        return _informe("navegador", [f"no existe {ruta}"])
    nav, node = _buscar_navegador(), shutil.which("node")
    if not nav or not node:
        falta = "Edge ni Chrome" if not nav else "node"
        return _informe("navegador", [], [f"no se encuentra {falta}: se omite la comprobación en el navegador"])
    with socket.socket() as s:  # puerto libre
        s.bind(("127.0.0.1", 0)); puerto = s.getsockname()[1]
    perfil = tempfile.mkdtemp(prefix="garmin-claude-nav-")
    args = [nav, "--headless=new", f"--remote-debugging-port={puerto}", f"--user-data-dir={perfil}",
            "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--disable-sync",
            "--disable-background-networking", "--disable-component-update", "--disable-default-apps",
            "--remote-allow-origins=*", "about:blank"]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    errores, avisos = [], []
    try:
        listo = False
        for _ in range(100):  # hasta 10 s para que abra el puerto de depuración
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{puerto}/json/version", timeout=1).read()
                listo = True; break
            except Exception:
                if proc.poll() is not None:
                    break
                time.sleep(0.1)
        if not listo:
            return _informe("navegador", ["el navegador no ha arrancado en modo sin ventana"])
        try:
            r = subprocess.run([node, str(ROOT / "comprobar_navegador.js"), str(puerto), ruta.as_uri()],
                               capture_output=True, text=True, encoding="utf-8", timeout=75)
        except subprocess.TimeoutExpired:
            return _informe("navegador", ["la comprobación no terminó en 75 s"])
        try:
            res = json.loads(r.stdout)
        except json.JSONDecodeError:
            return _informe("navegador", [f"respuesta no válida del script: {(r.stderr or r.stdout).strip()[:200]}"])
        errores, avisos = res["errores"], res["avisos"]
        v = res["resumen"]["vistas"]
        if v:
            vistas = v[0] if len(v) == 1 else ", ".join(v[:-1]) + " y " + v[-1]
            print(f"  {res['resumen']['pestanas']} pestañas en {vistas}; en cada vista, también la ficha de un día")
        return _informe("navegador", errores, avisos)
    finally:
        _cerrar(proc)
        for _ in range(20):  # Windows tarda un poco en soltar los ficheros del perfil
            shutil.rmtree(perfil, ignore_errors=True)
            if not Path(perfil).exists():
                break
            time.sleep(0.25)


# ----------------------------------------------------------------------------- reglas (spec 0020)

EXCLUIR = {".venv", ".git", "node_modules", "__pycache__"}
COBERTURA = {".py": "python.md", ".bat": "lanzadores.md"}  # cada fichero con esta extensión debe estar en esa regla


def _patrones(regla):
    """Lista de `paths:` del frontmatter de una regla (formato sencillo: una línea `- "patrón"` por patrón)."""
    t = regla.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", t, re.S)
    if not m:
        return []
    return re.findall(r"^\s*-\s*[\"']?([^\"'\n]+?)[\"']?\s*$", m.group(1), re.M)


def _ficheros(raiz, dentro_de_venv=False):
    """Ficheros del proyecto como rutas relativas POSIX (o solo los de .venv)."""
    base = raiz / ".venv" if dentro_de_venv else raiz
    if not base.exists():
        return []
    out = []
    for p in base.rglob("*"):
        rel = p.relative_to(raiz)
        if not dentro_de_venv and rel.parts and rel.parts[0] in EXCLUIR:
            continue
        # Spec Kit (spec 0076): sus scripts son de terceros y los cubre su propia instalación, no las reglas
        if rel.parts[:1] == (".specify",):
            continue
        # Copias de trabajo de las sesiones de Claude (spec 0077): son otros checkouts del repositorio, no ficheros
        # de este. Dentro de una copia, su raíz es la propia copia y no tiene .claude/worktrees/.
        if rel.parts[:2] == (".claude", "worktrees"):
            continue
        # Dependencias y compilados de la APK (spec 0032): son de terceros y se regeneran
        if rel.parts[:1] == ("apk",) and len(rel.parts) > 1 and rel.parts[1] in ("node_modules", "platforms", "plugins", "dist"):
            continue
        # App nativa (spec 0033): compilados de Gradle y su wrapper generado (gradlew.bat no es un lanzador nuestro)
        if rel.parts[:1] == ("android",) and (rel.name == "gradlew.bat" or "build" in rel.parts or ".gradle" in rel.parts or "dist" in rel.parts):
            continue
        if any(x in ("__pycache__", ".git") for x in rel.parts) or not p.is_file():
            continue
        out.append(rel.as_posix())
    return out


def reglas(raiz=None):
    from pathlib import PurePosixPath
    raiz = Path(raiz) if raiz else ROOT
    print("Comprobando las reglas de .claude/rules/")
    carpeta = raiz / ".claude" / "rules"
    errores, avisos = [], []
    if not carpeta.exists():
        return _informe("reglas", [f"no existe {carpeta}"])
    pat = {r.name: _patrones(r) for r in sorted(carpeta.glob("*.md"))}
    proyecto, venv = _ficheros(raiz), _ficheros(raiz, dentro_de_venv=True)
    casa = lambda f, p: PurePosixPath(f).full_match(p)
    for regla, ps in pat.items():
        for p in ps:
            if not any(casa(f, p) for f in proyecto):
                avisos.append(f"{regla}: el patrón «{p}» no coincide con ningún fichero del proyecto")
            dentro = next((f for f in venv if casa(f, p)), None)
            if dentro:
                errores.append(f"{regla}: el patrón «{p}» también coincide con ficheros de .venv (p. ej. {dentro})")
    for ext, regla in COBERTURA.items():
        if regla not in pat:
            errores.append(f"falta la regla {regla}"); continue
        for f in sorted(x for x in proyecto if x.endswith(ext)):
            if not any(casa(f, p) for p in pat[regla]):
                errores.append(f"{f} no está en `paths:` de {regla}: añádelo (las reglas listan los ficheros por nombre, spec 0011)")
    cubiertos = sum(1 for f in proyecto if any(f.endswith(e) for e in COBERTURA))
    print(f"  {len(pat)} reglas, {cubiertos} ficheros .py/.bat del proyecto, {len(venv)} ficheros en .venv")
    return _informe("reglas", errores, avisos)


# ----------------------------------------------------------------------------- git (spec 0080)

# Las mismas expresiones que .claude/rules/git.md y .githooks/comun.sh: si dejan de coincidir, error
RAMA_CAMBIO = r"^(feature|fix|hotfix|refactor|docs|chore)/[0-9]{4}-[a-z0-9][a-z0-9-]*$"
RAMA_ERRATA = r"^fix/errata-[a-z0-9][a-z0-9-]*$"
MENSAJE = r"^(feat|fix|docs|refactor|chore|test|style|perf)(\([0-9]{4}\))?!?: .+"
HOOKS_GIT = ("pre-commit", "commit-msg", "pre-push")
PRIMERA_VERSION = "v2026.12.06-1"   # desde este paso a main, cada merge lleva su etiqueta (spec 0078)
ETIQUETA = r"^v\d{4}\.\d{2}\.\d{2}-\d+$"


def _git(raiz, *args):
    r = subprocess.run(["git", *args], cwd=raiz, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else None


def git(raiz=None):
    """Lo que los hooks no pueden ver o se ha saltado: hooks activos, ramas, mensajes y etiquetas (spec 0080)."""
    raiz = Path(raiz) if raiz else ROOT
    print("Comprobando la política de Git")
    errores, avisos = [], []
    if _git(raiz, "rev-parse", "--git-dir") is None:
        return _informe("git", [], ["no es un repositorio de git: se omite la comprobación"])

    # 1. Hooks activos y presentes
    ruta_hooks = _git(raiz, "config", "core.hooksPath")
    if ruta_hooks != ".githooks":
        errores.append(f"core.hooksPath es «{ruta_hooks or 'sin poner'}»: actívalo con git config core.hooksPath .githooks")
    for h in HOOKS_GIT + ("comun.sh",):
        if not (raiz / ".githooks" / h).exists():
            errores.append(f"falta .githooks/{h}")
    # 2. Las expresiones de los hooks (las de Git y el bloqueo de Claude Code las leen de comun.sh) son estas
    comun = raiz / ".githooks" / "comun.sh"
    if comun.exists():
        t = comun.read_text(encoding="utf-8")
        for nombre, valor in (("RAMA_CAMBIO", RAMA_CAMBIO), ("RAMA_ERRATA", RAMA_ERRATA), ("MENSAJE", MENSAJE)):
            if f"{nombre}='{valor}'" not in t:
                errores.append(f".githooks/comun.sh: {nombre} no es la expresión de git.md y de comprobar.py")
    bloqueo = raiz / ".claude" / "hooks" / "rama-del-cambio.sh"
    ajustes = raiz / ".claude" / "settings.json"
    if not bloqueo.exists():
        errores.append("falta .claude/hooks/rama-del-cambio.sh (bloqueo de Claude Code)")
    elif "comun.sh" not in bloqueo.read_text(encoding="utf-8"):
        errores.append(".claude/hooks/rama-del-cambio.sh no usa las expresiones de .githooks/comun.sh")
    if not ajustes.exists() or "rama-del-cambio.sh" not in ajustes.read_text(encoding="utf-8"):
        errores.append(".claude/settings.json no registra el bloqueo rama-del-cambio.sh")

    # 3 y 4. Rama activa y sus commits
    base = "origin/main" if _git(raiz, "rev-parse", "--verify", "-q", "origin/main") else "main"
    # El checkout de una PR en GitHub Actions deja HEAD suelto: la rama es la de la PR (spec 0085)
    rama = _git(raiz, "symbolic-ref", "--short", "-q", "HEAD") or os.environ.get("GITHUB_HEAD_REF", "")
    commits = [c.split("\t", 1) for c in (_git(raiz, "log", "--no-merges", "--format=%h%x09%s", f"{base}..HEAD") or "").splitlines() if c]
    de_cambio = bool(re.match(RAMA_CAMBIO, rama) or re.match(RAMA_ERRATA, rama))
    if commits and not de_cambio:
        errores.append(f"la rama «{rama or 'HEAD suelto'}» tiene {len(commits)} commit(s) sobre {base} y no es una rama de cambio")
    numero = re.match(r"^[a-z]+/(\d{4})-", rama)
    for h, asunto in commits:
        m = re.match(MENSAJE, asunto)
        if not m:
            errores.append(f"commit {h}: «{asunto}» no sigue el formato tipo(NNNN): descripción")
        elif de_cambio and numero and m[2] != f"({numero[1]})":
            errores.append(f"commit {h}: el ámbito debe ser ({numero[1]}), el número de la rama")
        elif de_cambio and not numero and m[2]:
            errores.append(f"commit {h}: en una errata el mensaje va sin ámbito")

    # 5. Cada paso a main (merge de primer nivel) desde la primera versión tiene su etiqueta
    desde = _git(raiz, "rev-list", "-n1", PRIMERA_VERSION)
    if desde is None:
        avisos.append(f"no está la etiqueta {PRIMERA_VERSION}: se omite la comprobación de etiquetas")
    else:
        etiquetados = set()
        for linea in (_git(raiz, "for-each-ref", "--format=%(refname:short) %(objectname) %(*objectname)", "refs/tags") or "").splitlines():
            nombre, *objetos = linea.split()
            if re.match(ETIQUETA, nombre):
                etiquetados.update(objetos)
        for linea in (_git(raiz, "log", "--first-parent", "--merges", "--format=%H %h %s", base) or "").splitlines():
            completo, corto, asunto = linea.split(" ", 2)
            if completo not in etiquetados:
                errores.append(f"el paso a main {corto} («{asunto}») no tiene etiqueta vAAAA.MM.DD-N")
            if completo == desde:
                break
    print(f"  rama «{rama or 'HEAD suelto'}», {len(commits)} commit(s) sobre {base}")
    return _informe("git", errores, avisos)


# ----------------------------------------------------------------------------- transferencia (spec 0084)

ESTADOS_HANDOFF = {"análisis", "plan aprobado", "tareas preparadas", "implementación", "verificación", "cierre", "bloqueada"}
CAMPOS_HANDOFF = {
    "spec", "rama", "copia oficial", "agente emisor", "agente receptor", "estado",
    "fase completada", "siguiente tarea autorizada", "commit base", "aprobaciones",
    "comprobaciones", "bloqueos", "fecha",
}


def _campos_handoff(ruta):
    """Lee campos de un handoff sin ejecutarlo ni modificarlo."""
    try:
        texto = ruta.read_text(encoding="utf-8")
    except OSError as e:
        return None, [f"no se puede leer {ruta}: {e}"]
    campos = {}
    for linea in texto.splitlines():
        m = re.match(r"^\s*-\s*\*\*([^*]+)\*\*\s*:\s*(.*?)\s*$", linea)
        if m:
            campos[m.group(1).strip().lower()] = m.group(2).strip()
    return campos, []


def transferencia(ruta=None):
    """Valida un handoff contra la copia y la rama activas (spec 0084)."""
    ruta = Path(ruta) if ruta else ROOT / "handoff.md"
    if not ruta.is_absolute():
        ruta = ROOT / ruta
    print(f"Comprobando la transferencia {ruta.name}")
    campos, errores = _campos_handoff(ruta)
    if campos is None:
        return _informe("transferencia", errores)
    for campo in sorted(CAMPOS_HANDOFF - set(campos)):
        errores.append(f"handoff sin campo obligatorio «{campo}»")
    for campo in CAMPOS_HANDOFF & set(campos):
        if not campos[campo] or campos[campo].startswith("<"):
            errores.append(f"campo «{campo}» vacío o sin completar")
    raiz_salida = _git(ROOT, "rev-parse", "--show-toplevel")
    if raiz_salida is None:
        return _informe("transferencia", errores + ["la copia actual no es un repositorio Git"])
    raiz = Path(raiz_salida).resolve()
    rama = _git(raiz, "symbolic-ref", "--short", "-q", "HEAD") or ""
    if campos.get("rama") and campos["rama"] != rama:
        errores.append(f"rama activa «{rama}» distinta de «{campos['rama']}»")
    oficial = campos.get("copia oficial", "")
    if oficial and not oficial.startswith("<"):
        try:
            if Path(oficial).resolve() != raiz:
                errores.append(f"copia oficial «{oficial}» distinta de «{raiz}»")
        except OSError:
            errores.append(f"copia oficial no válida: «{oficial}»")
    if _git(raiz, "status", "--porcelain"):
        errores.append("hay cambios sin confirmar en la copia oficial")
    if _git(raiz, "config", "core.hooksPath") != ".githooks":
        errores.append("core.hooksPath no es .githooks")
    for hook in HOOKS_GIT:
        if not (raiz / ".githooks" / hook).exists():
            errores.append(f"falta .githooks/{hook}")
    if campos.get("estado", "") not in ESTADOS_HANDOFF:
        errores.append(f"estado no reconocido: «{campos.get('estado', '')}»")
    avisos = []
    commit = campos.get("commit base", "")
    if commit and not _git(raiz, "rev-parse", "--verify", "-q", f"{commit}^{{commit}}"):
        errores.append(f"no existe el commit base «{commit}»")
    elif commit:
        if subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=raiz, capture_output=True).returncode != 0:
            errores.append(f"el commit base «{commit[:7]}» no es antecesor de HEAD: el handoff es de otra rama o de otro historial")
        else:
            ruta_rel = ruta.resolve().relative_to(raiz).as_posix() if ruta.resolve().is_relative_to(raiz) else ""
            despues = [f for f in (_git(raiz, "diff", "--name-only", commit, "HEAD") or "").splitlines() if f and f != ruta_rel]
            if despues:
                avisos.append(f"después del commit base cambian {len(despues)} fichero(s) además del handoff: ¿está al día?")
    spec = campos.get("spec", "")
    spec_dir = raiz / "specs" / spec if spec and not spec.startswith("<") else None
    if spec_dir and not (spec_dir / "spec.md").exists():
        errores.append(f"no existe la spec indicada: {spec_dir / 'spec.md'}")
    elif spec_dir:
        # Estado y aprobaciones de la spec (regla sdd.md): sin ellas no se implementa.
        texto_spec = (spec_dir / "spec.md").read_text(encoding="utf-8")
        estado_spec = re.search(r"^\*\*Estado\*\*\s*:\s*(.+?)\s*$", texto_spec, re.M)
        estado_spec = estado_spec.group(1).strip().lower() if estado_spec else ""
        registro = texto_spec.split("## Registro de cambios", 1)[1] if "## Registro de cambios" in texto_spec else ""
        aprobada_spec = re.search(r"aprueba\w*[^\n|]*?\b(?:spec|especificaci)", registro, re.I)
        aprobado_plan = re.search(r"aprueba\w*\s+(?:la\s+|el\s+)?plan", registro, re.I)
        fase = campos.get("estado", "")
        if fase not in {"análisis", "bloqueada"} and not aprobada_spec:
            errores.append("el registro de la spec no recoge la aprobación de la spec")
        if fase in {"tareas preparadas", "implementación", "verificación", "cierre"}:
            if not aprobado_plan:
                errores.append("el registro de la spec no recoge la aprobación del plan")
            if estado_spec not in {"aprobada", "en curso"}:
                errores.append(f"la spec está «{estado_spec or 'sin estado'}»: debe estar «aprobada» o «en curso»")
    if spec_dir and (spec_dir / "tasks.md").exists():
        pendientes = re.findall(r"^- \[ \] (T\d+)", (spec_dir / "tasks.md").read_text(encoding="utf-8"), re.M)
        siguiente = campos.get("siguiente tarea autorizada", "")
        if pendientes and siguiente and not siguiente.startswith("<") and pendientes[0] not in siguiente:
            errores.append(f"la primera tarea pendiente es {pendientes[0]}, no «{siguiente}»")
    worktrees = _git(raiz, "worktree", "list", "--porcelain") or ""
    usos = []
    for bloque in re.split(r"\n\s*\n", worktrees):
        ruta_wt = re.search(r"^worktree (.+)$", bloque, re.M)
        rama_wt = re.search(r"^branch refs/heads/(.+)$", bloque, re.M)
        if ruta_wt and rama_wt and rama_wt.group(1) == rama and Path(ruta_wt.group(1)).resolve() != raiz:
            usos.append(ruta_wt.group(1))
    if usos:
        errores.append("la rama puede estar usada por otros worktrees: " + ", ".join(usos))
    print(f"  rama «{rama or 'HEAD suelto'}», estado «{campos.get('estado', '')}»")
    return _informe("transferencia", errores, avisos)


# ----------------------------------------------------------------------------- auditoria (spec 0086)

CAMPOS_AUDITORIA = ("spec", "commit auditado", "commit anterior", "auditor", "estado", "riesgo", "justificación del riesgo",
                    "nivel de auditoría", "veredicto", "ciclos de corrección", "verificación final", "ci", "fecha")
VEREDICTOS = ("APROBADA", "APROBADA CON OBSERVACIONES", "BLOQUEADA")
ESTADOS_AUDITORIA = ("preparada", "en curso", "corregir", "verificada", "cerrada")
NIVELES_RIESGO = {"menor": ("automática", "independiente"), "funcional": ("automática", "independiente"),
                  "crítico": ("independiente",)}
MAX_CICLOS = 2   # dos correcciones; la auditoría tras la segunda es la verificación final
COLUMNAS_HALLAZGO = ("ID", "gravedad", "fichero y líneas", "descripción", "evidencia", "impacto", "resolución", "estado")


def _tabla(texto, titulo):
    """Filas de la tabla Markdown que sigue a «## titulo», sin la cabecera; None si falta la sección o la tabla."""
    m = re.search(rf"^## {re.escape(titulo)}\s*$(.*?)(?=^## |\Z)", texto, re.M | re.S)
    if not m:
        return None
    lineas = [l.strip() for l in m[1].splitlines() if l.strip().startswith("|")]
    if len(lineas) < 2:
        return None
    return [[c.strip() for c in re.split(r"(?<!\\)\|", l.strip("|"))] for l in lineas[2:]]


def _auditoria_comprobaciones(filas, errores):
    """Devuelve los motivos por los que las comprobaciones impiden aprobar (FR-012)."""
    bloqueos, vistas = [], {}
    for f in filas:
        if len(f) != 4:
            errores.append(f"comprobaciones: fila con {len(f)} columnas, deben ser 4: {f[:1]}")
            continue
        nombre, obligatoria, resultado, motivo = f[0].strip("`"), f[1].lower(), f[2].lower(), f[3]
        if not nombre or obligatoria not in ("sí", "no") or resultado not in ("superada", "fallida", "omitida"):
            errores.append(f"comprobación «{nombre}»: obligatoria debe ser «sí» o «no» y el resultado «superada», «fallida» u «omitida»")
            continue
        if resultado == "omitida" and motivo in ("", "—"):
            errores.append(f"comprobación «{nombre}» omitida sin motivo")
        vistas[nombre] = (obligatoria, resultado)
        if obligatoria == "sí" and resultado != "superada":
            bloqueos.append(f"comprobación obligatoria «{nombre}» {resultado}")
    if "ci" not in vistas:
        errores.append("falta la comprobación «ci»")
    elif vistas["ci"][0] != "sí":
        errores.append("la comprobación «ci» es obligatoria")
    cuenta = {r: sum(v[1] == r for v in vistas.values()) for r in ("superada", "fallida", "omitida")}
    print("  comprobaciones: " + ", ".join(f"{n} {r}(s)" for r, n in cuenta.items()))
    return bloqueos


def _auditoria_hallazgos(filas, ciclos, errores):
    """Valida cada hallazgo (FR-004). Devuelve (motivos de bloqueo, hay observaciones aceptadas)."""
    bloqueos, aceptados, ids = [], False, set()
    for f in filas:
        if len(f) != len(COLUMNAS_HALLAZGO):
            errores.append(f"hallazgos: fila con {len(f)} columnas, deben ser {len(COLUMNAS_HALLAZGO)}: {f[:1]}")
            continue
        h = dict(zip(COLUMNAS_HALLAZGO, f))
        ident = h["ID"] or "(sin ID)"
        vacios = [c for c, v in h.items() if not v or v.startswith("<") or (v == "—" and c != "fichero y líneas")]
        if vacios:
            errores.append(f"hallazgo {ident}: sin {', '.join(vacios)}")
        if ident in ids:
            errores.append(f"hallazgo {ident}: ID repetido")
        ids.add(ident)
        gravedad, estado = h["gravedad"], h["estado"].lower()
        if gravedad not in ("P0", "P1", "P2", "P3") or estado not in ("abierto", "corregido", "aceptado"):
            errores.append(f"hallazgo {ident}: gravedad P0–P3 y estado «abierto», «corregido» o «aceptado»")
            bloqueos.append(f"hallazgo {ident} sin clasificar")
            continue
        grave = gravedad in ("P0", "P1")
        if estado == "aceptado" and grave:
            errores.append(f"hallazgo {ident}: un {gravedad} no se puede aceptar, solo corregir")
        if estado == "corregido" and ciclos == 0:
            errores.append(f"hallazgo {ident}: figura corregido sin ningún ciclo de corrección")
        if estado == "abierto" or (estado == "aceptado" and grave):
            bloqueos.append(f"hallazgo {ident} ({gravedad}) sin {'corregir' if grave else 'aceptar ni corregir'}")
        elif estado == "aceptado":
            aceptados = True
    print(f"  hallazgos: {len(filas)}")
    return bloqueos, aceptados


def _auditoria_vigencia(raiz, spec, commit, objetivo, errores):
    """FR-007: el informe solo vale para lo auditado. Después solo pueden cambiar su audit.md y su handoff.md."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        errores.append("«commit auditado» debe ser el hash completo (40 caracteres)")
        return
    if _git(raiz, "rev-parse", "--verify", "-q", f"{commit}^{{commit}}") is None:
        errores.append(f"no existe el commit auditado {commit[:7]}")
        return
    destino = _git(raiz, "rev-parse", "--verify", "-q", f"{objetivo}^{{commit}}")
    if destino is None:
        errores.append(f"no existe el commit objetivo «{objetivo}»")
        return
    if _git(raiz, "merge-base", "--is-ancestor", commit, destino) is None:
        errores.append(f"informe obsoleto: {commit[:7]} no es antecesor del commit objetivo {destino[:7]}")
        return
    permitidos = {f"specs/{spec}/audit.md", f"specs/{spec}/handoff.md"}
    # Commit a commit, para que un cambio deshecho después no pase desapercibido
    cambios = set((_git(raiz, "log", "--no-renames", "-m", "--format=", "--name-only", f"{commit}..{destino}") or "").splitlines())
    if destino == _git(raiz, "rev-parse", "HEAD"):   # lo que aún no está confirmado también cuenta
        for linea in (_git(raiz, "--no-optional-locks", "status", "--porcelain", "--no-renames", "-uall") or "").splitlines():
            cambios.add(linea[2:].strip().strip('"'))   # _git() recorta el primer espacio de la salida
    fuera = sorted(c for c in cambios if c and c not in permitidos)
    if fuera:
        errores.append(f"informe obsoleto: después del commit auditado cambian {len(fuera)} fichero(s) ({', '.join(fuera[:3])})")


def auditoria(ruta=None, objetivo=None):
    """Puerta de integración (spec 0086): sale con 0 solo si el informe es válido, vigente y aprueba. Solo lee."""
    ruta = Path(ruta) if ruta else ROOT / "audit.md"
    if not ruta.is_absolute():
        ruta = ROOT / ruta
    print(f"Comprobando la auditoría {ruta.name}")
    campos, errores = _campos_handoff(ruta)
    if campos is None:
        return _informe("auditoria", errores)
    texto = ruta.read_text(encoding="utf-8")
    for c in CAMPOS_AUDITORIA:
        if not campos.get(c) or campos[c].startswith("<"):
            errores.append(f"campo «{c}» ausente o sin completar")
    if errores:
        return _informe("auditoria", errores)

    spec = campos["spec"]
    if not re.fullmatch(r"\d{4}-[a-z0-9-]+", spec):
        return _informe("auditoria", [f"«spec» no es el nombre de una carpeta de specs: «{spec}»"])
    for f in ("spec.md", "plan.md", "tasks.md", "handoff.md"):
        if not (ROOT / "specs" / spec / f).exists():
            errores.append(f"falta specs/{spec}/{f}: sin él la auditoría no es válida")

    veredicto, estado = campos["veredicto"], campos["estado"]
    if veredicto not in VEREDICTOS:
        errores.append(f"veredicto «{veredicto}» no es {' / '.join(VEREDICTOS)}")
    if estado not in ESTADOS_AUDITORIA:
        errores.append(f"estado «{estado}» no es {' / '.join(ESTADOS_AUDITORIA)}")
    elif estado in ("preparada", "en curso"):
        errores.append(f"la auditoría está «{estado}»: todavía no sirve para integrar")
    elif (estado == "corregir") != (veredicto == "BLOQUEADA"):
        errores.append(f"estado «{estado}» no cuadra con el veredicto «{veredicto}»")

    riesgo, nivel = campos["riesgo"], campos["nivel de auditoría"]
    if riesgo not in NIVELES_RIESGO:
        errores.append(f"riesgo «{riesgo}» no es menor, funcional ni crítico")
    elif nivel not in NIVELES_RIESGO[riesgo]:
        errores.append(f"un cambio {riesgo} exige auditoría {' o '.join(NIVELES_RIESGO[riesgo])}, no «{nivel}»")
    if nivel == "independiente" and "claude" in campos["auditor"].lower():
        errores.append("auditoría independiente: no puede auditar quien implementa (Claude Code)")

    ciclos = int(campos["ciclos de corrección"]) if campos["ciclos de corrección"].isdigit() else None
    final = campos["verificación final"]
    if ciclos is None or final not in ("sí", "no"):
        errores.append("«ciclos de corrección» es un número y «verificación final», «sí» o «no»")
        ciclos = 0
    elif ciclos > MAX_CICLOS:
        errores.append(f"{ciclos} ciclos: el límite son {MAX_CICLOS}. BLOQUEADA, decide el propietario")
    elif (final == "sí") != (ciclos == MAX_CICLOS):
        errores.append(f"la verificación final es la auditoría tras la corrección {MAX_CICLOS}: «sí» solo con {MAX_CICLOS} ciclos")

    commit, anterior = campos["commit auditado"], campos["commit anterior"]
    _auditoria_vigencia(ROOT, spec, commit, objetivo or "HEAD", errores)
    if ciclos and not re.fullmatch(r"[0-9a-f]{40}", anterior):
        errores.append("tras una corrección, «commit anterior» es el hash completo auditado antes")
    elif ciclos and (anterior == commit or _git(ROOT, "merge-base", "--is-ancestor", anterior, commit) is None):
        errores.append("una corrección exige un commit nuevo, posterior al «commit anterior»")
    elif not ciclos and anterior != "ninguno":
        errores.append("sin correcciones, «commit anterior» es «ninguno»")

    comprobaciones, hallazgos = _tabla(texto, "Comprobaciones"), _tabla(texto, "Hallazgos")
    bloqueos, aceptados = [], False
    if comprobaciones is None:
        errores.append("falta la tabla «Comprobaciones»")
    else:
        bloqueos += _auditoria_comprobaciones(comprobaciones, errores)
    if hallazgos is None:
        errores.append("falta la tabla «Hallazgos» (vacía si no hay ninguno)")
    else:
        mas, aceptados = _auditoria_hallazgos(hallazgos, ciclos, errores)
        bloqueos += mas

    # El veredicto declarado tiene que salir de lo anterior (FR-005, FR-006). BLOQUEADA siempre se admite
    if veredicto in VEREDICTOS and veredicto != "BLOQUEADA":
        esperado = "BLOQUEADA" if bloqueos else "APROBADA CON OBSERVACIONES" if aceptados else "APROBADA"
        if veredicto != esperado:
            errores.append(f"con este contenido el veredicto es {esperado}, no {veredicto}"
                           + (f" ({'; '.join(bloqueos[:3])})" if bloqueos else ""))
    elif veredicto == "BLOQUEADA":
        motivo = "; ".join(bloqueos[:3]) or "decisión del auditor"
        if ciclos >= MAX_CICLOS:
            motivo += f". Agotados los {MAX_CICLOS} ciclos: decide el propietario"
        errores.append(f"veredicto BLOQUEADA, no se puede integrar: {motivo}")
    print(f"  spec {spec}, veredicto «{veredicto}», commit {commit[:7]}")
    return _informe("auditoria", errores)


# ----------------------------------------------------------------------------- topologia (spec 0089)

CAPAS_BACKEND = ("api", "cli", "config", "domain", "integrations", "repositories", "schemas", "services")
# Lo que el frontend no puede nombrar: la base, Garmin y las puertas de datos (FR-008 y FR-009)
PROHIBIDO_EN_FRONTEND = re.compile(r"pg8000|garminconnect|datos_bd|plan_bd|app\.repositories|garmin_tokens|SUPABASE_DB_URL|GARMIN_DB_URL|postgres(?:ql)?://")


# Lo único de ui/ que puede ir en la página (spec 0089, T058): formato, nombres de los tipos, lo que apunta el usuario
# y comparar sin conexión. El resto son cálculos y los entrega el backend.
UI_DE_PRESENTACION = ("formato", "tipos", "notas", "comidas", "comparar")
UI_CON_CALCULOS = ("plan", "salud", "forma", "actividad", "agenda", "nutricion", "articulos", "peso", "resumen")
# Cálculos de la comparación: solo pages/comparar.js los llama, y solo sin la API (excepción de T056)
SOLO_SIN_CONEXION = ("compararActividades", "resumenComparacion", "textoParaClaude")
FUNCION_JS = re.compile(r"^(?:async\s+)?function\s+(\w+)|^const\s+(\w+)\s*=\s*(?:\([^()\n]*\)|\w+)\s*=>", re.M)


def _calculos_en_frontend(base, ficheros):
    """El frontend no ensambla ni llama a los cálculos de ui/*.js."""
    def funciones(ruta):
        return {a or b for a, b in FUNCION_JS.findall(ruta.read_text(encoding="utf-8"))}

    errores = []
    ensamblador = base / "frontend" / "ensamblar.py"
    if ensamblador.is_file():
        m = re.search(r"^LOGICA_UI = \(([^)]*)\)", ensamblador.read_text(encoding="utf-8"), re.M)
        for nombre in re.findall(r'"(\w+)"', m.group(1) if m else ""):
            if nombre not in UI_DE_PRESENTACION:
                errores.append(f"frontend/ensamblar.py mete ui/{nombre}.js en la página: esos cálculos son del backend")
    codigo = [f for f in ficheros if f.suffix in (".js", ".html")]
    propias = set().union(*(funciones(f) for f in codigo)) if codigo else set()
    prohibidas = set()
    for nombre in UI_CON_CALCULOS:
        ruta = base / "ui" / f"{nombre}.js"
        if ruta.is_file():
            prohibidas |= funciones(ruta)
    prohibidas -= propias  # presentación que el frontend define por su cuenta
    for f in codigo:
        texto = f.read_text(encoding="utf-8", errors="replace")
        donde = f.relative_to(base).as_posix()
        for marca in re.findall(r"/\*__(\w+?)_JS__\*/", texto):
            if marca != "PAGINA" and marca.lower() not in UI_DE_PRESENTACION:
                errores.append(f"{donde} incluye ui/{marca.lower()}.js, que tiene cálculos")
        for nombre in sorted(prohibidas):
            if re.search(rf"(?<![.\w]){nombre}\(", texto):
                errores.append(f"{donde} llama a {nombre}() de ui/: la página solo pinta las vistas del backend")
        if f.name != "comparar.js":
            for nombre in SOLO_SIN_CONEXION:
                if re.search(rf"(?<![.\w]){nombre}\(", texto):
                    errores.append(f"{donde} compara con {nombre}(): solo la página sin conexión, en pages/comparar.js")
    return errores


# Web de React (spec 0093): lo que cada carpeta de src/ no puede importar
CAPAS_REACT_PROHIBIDAS = {"api": ("app", "components", "features"), "data": ("app", "components", "features"),
                          "utils": ("api", "app", "components", "data", "features"),
                          "components/ui": ("api", "app", "data", "features")}
IMPORTACION_TS = re.compile(r"""(?:\bfrom\s+|\bimport\s*\(\s*|^\s*import\s+)['"]([^'"]+)['"]""", re.M)


def _modulo_ts(fuentes, desde, ruta):
    """El fichero de src/ al que apunta una importación, o None si es un paquete o no es código."""
    if ruta.startswith("@/"):
        destino = fuentes / ruta[2:]
    elif ruta.startswith("."):
        destino = desde.parent / ruta
    else:
        return None
    for candidato in (destino, *(destino.parent / (destino.name + s) for s in (".ts", ".tsx", ".d.ts")),
                      destino / "index.ts", destino / "index.tsx"):
        if candidato.is_file() and candidato.suffix in (".ts", ".tsx", ".js"):
            return candidato.resolve()
    return None


def _arquitectura_react(base):
    """Capas, ciclos, un solo cliente de la API, ECharts en un solo sitio, nada externo ni HTML sin escapar."""
    fuentes = (base / "frontend" / "src").resolve()
    ficheros = sorted(f for f in fuentes.rglob("*") if f.suffix in (".ts", ".tsx") and f.is_file()) \
        if fuentes.is_dir() else []
    errores, grafo = [], {}
    for f in ficheros:
        texto = f.read_text(encoding="utf-8", errors="replace")
        rel = f.relative_to(fuentes).as_posix()
        donde = f"frontend/src/{rel}"
        generado = rel.startswith("api/generated/")
        m = PROHIBIDO_EN_FRONTEND.search(texto)
        if m and not generado:
            errores.append(f"{donde} nombra «{m.group(0)}»: el frontend solo usa la API")
        if "dangerouslySetInnerHTML" in texto or re.search(r"\.innerHTML\s*=", texto):
            errores.append(f"{donde} mete HTML sin escapar")
        externo = re.search(r"""['"`]https?://(?!127\.0\.0\.1|localhost|www\.w3\.org)[^'"`\s]+""", texto)
        if externo and not generado:
            errores.append(f"{donde} nombra una dirección externa: la web funciona sin internet")
        if not rel.startswith("api/") and re.search(r"(?<![.\w])fetch\(|XMLHttpRequest|new WebSocket", texto):
            errores.append(f"{donde} hace peticiones por su cuenta: van por src/api/")
        importadas = IMPORTACION_TS.findall(texto)
        if not rel.startswith("components/charts/") and any(r == "echarts" or r.startswith("echarts/")
                                                            for r in importadas):
            errores.append(f"{donde} importa ECharts: las gráficas van en src/components/charts/")
        grafo[f] = []
        for ruta in importadas:
            destino = _modulo_ts(fuentes, f, ruta)
            if destino is None:
                continue
            grafo[f].append(destino)
            if destino.suffix == ".js":
                errores.append(f"{donde} importa {ruta}: la web de React no usa la web anterior")
                continue
            otro = destino.relative_to(fuentes).as_posix()
            for capa, prohibidas in CAPAS_REACT_PROHIBIDAS.items():
                if rel.startswith(capa + "/") and otro.split("/")[0] in prohibidas:
                    errores.append(f"{donde} importa {otro}: {capa}/ no depende de {otro.split('/')[0]}/")
    visto, camino = {}, []

    def recorrer(f):
        visto[f] = "en curso"
        camino.append(f)
        for otro in grafo.get(f, []):
            if visto.get(otro) == "en curso":
                ciclo = camino[camino.index(otro):] + [otro]
                errores.append("dependencia circular: " + " → ".join(x.relative_to(fuentes).as_posix() for x in ciclo))
            elif otro not in visto:
                recorrer(otro)
        camino.pop()
        visto[f] = "hecho"

    for f in grafo:
        if f not in visto:
            recorrer(f)
    for orden in ("generar_dashboard", "servidor_local"):
        ruta = base / "backend" / "app" / "cli" / f"{orden}.py"
        if ruta.is_file() and re.search(r"^\s*(?:from|import)\b.*\bensamblar\b|ensamblar\.py",
                                        ruta.read_text(encoding="utf-8", errors="replace"), re.M):
            errores.append(f"backend/app/cli/{orden}.py usa la web anterior: la página la monta frontend/montaje.py")
    return errores, len(ficheros)


def topologia(raiz=None):
    """Estructura de backend/ y frontend/, y que el frontend no toque la base ni Garmin ni calcule."""
    base = Path(raiz) if raiz else ROOT
    print("Comprobando la topología de backend y frontend")
    errores = [f"falta la carpeta backend/app/{c}" for c in CAPAS_BACKEND if not (base / "backend" / "app" / c).is_dir()]
    errores += [f"falta {f}" for f in ("backend/pyproject.toml", "backend/requirements.lock")
                if not (base / f).is_file()]
    fuentes = base / "frontend" / "src"
    if not fuentes.is_dir():
        errores.append("falta la carpeta frontend/src")
    ficheros = [f for f in fuentes.rglob("*") if f.suffix in (".js", ".html", ".css", ".json")] if fuentes.is_dir() else []
    for f in ficheros:
        m = PROHIBIDO_EN_FRONTEND.search(f.read_text(encoding="utf-8", errors="replace"))
        if m:
            errores.append(f"{f.relative_to(base).as_posix()} nombra «{m.group(0)}»: el frontend solo usa la API")
    errores += _calculos_en_frontend(base, ficheros)
    # Spec 0091: el Python de producto vive en backend/ y no queda ninguna conexión a una base remota
    errores += [f"{f.name} está en la raíz: el Python de producto va en backend/" for f in sorted(base.glob("*.py"))
                if f.name != "comprobar.py"]
    activos = [*(base / "backend" / "app").rglob("*.py"), *base.glob("*.bat"), base / ".env.example"]
    errores += [f"{f.relative_to(base).as_posix()} nombra la base remota anterior" for f in activos
                if f.is_file() and re.search(r"(?i)supabase", f.read_text(encoding="utf-8", errors="replace"))]
    de_react, modulos = _arquitectura_react(base)
    errores += de_react
    print(f"  {len(CAPAS_BACKEND)} capas del backend, {len(ficheros)} ficheros del frontend y {modulos} módulos de React")
    return _informe("topologia", errores)


# ----------------------------------------------------------------------------- contrato de la API v1 (spec 0089)

OPENAPI_V1 = ROOT / "docs" / "openapi-v1.json"


def _api_generada():
    """(aplicación, texto del OpenAPI que genera). No abre la base ni la red."""
    for carpeta in (str(ROOT / "backend"), str(ROOT)):
        if carpeta not in sys.path:
            sys.path.insert(0, carpeta)
    from app.main import crear_app
    app = crear_app()
    return app, json.dumps(app.openapi(), ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def contrato(accion=None):
    """docs/openapi-v1.json es lo que genera la API (spec 0089, T043). «actualizar» lo reescribe."""
    print("Comprobando el contrato generado de la API v1")
    if accion not in (None, "actualizar"):
        return _informe("contrato", [f"opción desconocida «{accion}» (solo «actualizar»)"])
    app, texto = _api_generada()
    errores = []
    if accion == "actualizar":
        OPENAPI_V1.write_text(texto, encoding="utf-8", newline="\n")
    elif not OPENAPI_V1.is_file() or OPENAPI_V1.read_text(encoding="utf-8") != texto:
        errores.append("docs/openapi-v1.json no es el que genera la API: ejecuta «comprobar.py contrato actualizar»")
    print(f"  {len(app.openapi()['paths'])} rutas v1")
    return _informe("contrato", errores)


# ----------------------------------------------------------------------------- ci (spec 0085)

CHECK_CI = "CI / calidad obligatoria"   # workflow «CI», job «calidad obligatoria»: el nombre que verá el ruleset de main
PLAN_FICTICIO = ROOT / "ci" / "plan_ficticio.json"
PRUEBAS_TRANSFERENCIA = ROOT / "specs" / "0084-flujo-handoff" / "pruebas_transferencia.py"
PRUEBAS_AUDITORIA = ROOT / "specs" / "0086-auditoria-independiente" / "pruebas_auditoria.py"
PRUEBAS_CONEXION = ROOT / "backend" / "tests" / "unit" / "test_conexion.py"


def _ficheros_git(*patrones):
    salida = _git(ROOT, "ls-files", "--", *patrones)
    return [ROOT / f for f in (salida or "").splitlines() if f]


def _ci_sintaxis_python(_=None):
    print("Comprobando la sintaxis de los .py de git")
    errores, ficheros = [], _ficheros_git("*.py")
    for f in ficheros:
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")   # sin escribir .pyc
        except SyntaxError as e:
            errores.append(f"{f.relative_to(ROOT).as_posix()}, línea {e.lineno}: {e.msg}")
    print(f"  {len(ficheros)} ficheros")
    return _informe("sintaxis-python", errores)


def _ci_sintaxis_js(_=None):
    print("Comprobando la sintaxis de los .js de git")
    errores, ficheros = [], _ficheros_git("*.js")
    for f in ficheros:
        r = subprocess.run([shutil.which("node"), "--check", str(f)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode:
            lineas = r.stderr.strip().splitlines() or ["error"]
            motivo = next((l for l in lineas if "Error" in l), lineas[-1])   # la última línea es la versión de Node
            errores.append(f"{f.relative_to(ROOT).as_posix()}: {motivo.strip()}")
    print(f"  {len(ficheros)} ficheros")
    return _informe("sintaxis-js", errores)


def _ci_conexion(_=None):
    print("Pruebas aisladas de la conexión (specs 0088 y 0091: solo la base local; .env ficticio, sin red)")
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": str(ROOT / "backend")}
    r = subprocess.run([sys.executable, "-m", "unittest", "tests.unit.test_conexion"], cwd=ROOT / "backend",
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=entorno, timeout=600)
    print("\n".join(r.stderr.strip().splitlines()[-30 if r.returncode else -3:]))
    return r.returncode


def _ci_auditoria(_=None):
    print("Pruebas aisladas de la auditoría (repositorio temporal)")
    return _ci_pruebas(PRUEBAS_AUDITORIA)


def _ci_transferencia(_=None):
    print("Pruebas aisladas de la transferencia (clon temporal, sin subida)")
    return _ci_pruebas(PRUEBAS_TRANSFERENCIA)


def _ci_pruebas(script):
    r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=600)
    print(r.stdout.rstrip())
    if r.returncode and r.stderr.strip():
        print(r.stderr.strip()[-1500:])
    return r.returncode


def _ci_backend(_=None):
    print("Pruebas del backend (sin base real, sin Garmin y sin .env)")
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": os.pathsep.join([str(ROOT), str(ROOT / "backend")])}
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=ROOT / "backend",
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=entorno, timeout=900)
    salida = r.stderr.strip().splitlines()
    print("\n".join(salida[-40:] if r.returncode else salida[-3:]))   # unittest informa por la salida de error
    return r.returncode


def _ci_frontend(_=None):
    print("Pruebas del frontend sin navegador")
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    codigo = 0
    for orden in ([sys.executable, "-m", "unittest", "discover", "-s", "frontend/tests"],
                  [shutil.which("node"), "--test", "frontend/tests/http-client.test.js"]):
        r = subprocess.run(orden, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=entorno, timeout=600)
        if r.returncode:
            print((r.stdout + r.stderr).strip()[-2000:])
        codigo = codigo or r.returncode
    return codigo


def _matriz_ci():
    """La matriz de CI: (id, qué comprueba, obligatoria, requisitos, función o motivo de la omisión).

    Requisitos: ("programa", nombre), ("modulo", nombre) o ("fichero", ruta). Se miran antes de ejecutar: algunos
    modos salen con 0 y un aviso si no tienen Node, y eso no puede contar como superado."""
    return [
        ("sintaxis-python", "sintaxis de los .py", True, [("programa", "git")], _ci_sintaxis_python),
        ("sintaxis-js", "sintaxis de los .js", True, [("programa", "git"), ("programa", "node")], _ci_sintaxis_js),
        ("specs", "specs cerradas", True, [], lambda: specs(encadenar=False)),
        ("reglas", "reglas de .claude/rules/", True, [], reglas),
        ("docs", "ingeniería inversa al día", True, [("programa", "git")], docs),
        ("git", "política de Git", True, [("programa", "git")], git),
        ("comparar", "lógica de comparar entrenamientos", True, [("programa", "node")], comparar),
        ("entrenamientos", "scripts de entrenamientos con Garmin falso", True, [("modulo", "garminconnect")], entrenamientos),
        ("servidor", "defensas de la API y de sincronizar", True, [], servidor),
        ("coherencia", "coherencia con el plan ficticio", True, [("programa", "node"), ("fichero", PLAN_FICTICIO)],
         lambda: coherencia(PLAN_FICTICIO)),
        ("transferencia", "pruebas aisladas de la transferencia", True,
         [("programa", "git"), ("fichero", PRUEBAS_TRANSFERENCIA)], _ci_transferencia),
        ("contrato-ci", "contrato de resultados de la matriz", True, [], _ci_contrato),
        ("auditoria", "pruebas aisladas de la auditoría", True, [("programa", "git"), ("fichero", PRUEBAS_AUDITORIA)],
         _ci_auditoria),
        ("conexion", "solo la base local y errores sin la cadena", True, [("fichero", PRUEBAS_CONEXION)],
         _ci_conexion),
        ("topologia", "estructura de backend y frontend", True, [], topologia),
        ("backend", "unitarias, integración con dobles y contratos del backend", True,
         [("modulo", "fastapi"), ("modulo", "pg8000"), ("programa", "node")], _ci_backend),
        ("contrato-api", "OpenAPI generado", True, [("modulo", "fastapi")], contrato),
        ("frontend", "pruebas del frontend sin navegador", True, [("programa", "node")], _ci_frontend),
        ("regresion", "regresión de la web en el navegador", False, [],
         "necesita Edge o Chrome y los puertos 5180–5182: se ejecuta en local (frontend/tests/*-regression.js)"),
        ("dashboard", "dashboard.html", False, [], "necesita dashboard.html, que se genera con el plan de la base"),
        ("plan", "plan de la base", False, [], "lee el plan de la base: CI no tiene credenciales"),
        ("navegador", "pestañas en Edge o Chrome", False, [], "necesita dashboard.html y Edge o Chrome"),
        ("apk", "APK de Cordova", False, [], "necesita apk/www/index.html, generado con los datos del usuario"),
        ("android", "app nativa", False, [], "necesita datos.json, generado con los datos del usuario"),
        ("connectiq", "app del reloj", False, [], "necesita los datos del reloj, generados con los datos del usuario"),
    ]


def _falta(requisito):
    tipo, que = requisito
    if tipo == "programa":
        return None if shutil.which(que) else f"falta {que}"
    if tipo == "modulo":
        import importlib.util
        return None if importlib.util.find_spec(que) else f"falta el módulo {que}"
    return None if Path(que).exists() else f"falta {Path(que).relative_to(ROOT).as_posix() if Path(que).is_relative_to(ROOT) else que}"


def _ejecutar_matriz(matriz, simular=""):
    """Ejecuta la matriz y devuelve (resultados, código): 0 solo si todas las obligatorias están en OK."""
    import time
    forzar = dict(x.split(":", 1)[::-1] for x in simular.split(",") if ":" in x)   # {id: "fallo" | "omision"}
    resultados = []
    for ident, que, obligatoria, requisitos, accion in matriz:
        r = {"id": ident, "que": que, "obligatoria": obligatoria, "estado": "OK", "motivo": "", "segundos": 0.0}
        faltan = [m for m in map(_falta, requisitos) if m]
        if not callable(accion):
            r.update(estado="OMITIDA", motivo=accion)
        elif forzar.get(ident) == "omision":
            r.update(estado="OMITIDA", motivo="omisión simulada (COMPROBAR_CI_SIMULAR)")
        elif faltan:
            r.update(estado="OMITIDA", motivo="; ".join(faltan))
        elif forzar.get(ident) == "fallo":
            r.update(estado="ERROR", motivo="fallo simulado (COMPROBAR_CI_SIMULAR)")
        else:
            print(f"\n== {ident} ==")
            t = time.monotonic()
            try:
                codigo = accion()
                if codigo:
                    r.update(estado="ERROR", motivo=f"salida {codigo}")
            except Exception as e:  # noqa: BLE001 — una comprobación que se rompe es un ERROR, no para la matriz
                r.update(estado="ERROR", motivo=f"excepción {type(e).__name__}")
            r["segundos"] = round(time.monotonic() - t, 1)
        resultados.append(r)
    codigo = 1 if any(r["obligatoria"] and r["estado"] != "OK" for r in resultados) else 0
    return resultados, codigo


def _ci_contrato(_=None):
    """El contrato de la matriz con entradas sintéticas: lo que tiene que dar OK, ERROR u OMITIDA y el código."""
    print("Comprobando el contrato de resultados de la matriz")
    bien, mal = (lambda: 0), (lambda: 1)

    def rota():
        raise RuntimeError("rota")

    no_hay = [("programa", "programa-que-no-existe-0085")]
    casos = [  # (nombre, matriz, simular, estados esperados, código esperado)
        ("todo en OK y una opcional omitida", [("a", "", True, [], bien), ("b", "", False, [], "opcional")], "",
         ["OK", "OMITIDA"], 0),
        ("obligatoria con fallo", [("a", "", True, [], bien), ("b", "", True, [], mal)], "", ["OK", "ERROR"], 1),
        ("obligatoria que lanza una excepción", [("a", "", True, [], rota)], "", ["ERROR"], 1),
        ("obligatoria sin su requisito", [("a", "", True, no_hay, bien)], "", ["OMITIDA"], 1),
        ("opcional sin su requisito", [("a", "", True, [], bien), ("b", "", False, no_hay, bien)], "", ["OK", "OMITIDA"], 0),
        ("fallo simulado", [("a", "", True, [], bien)], "fallo:a", ["ERROR"], 1),
        ("omisión simulada", [("a", "", True, [], bien)], "omision:a", ["OMITIDA"], 1),
    ]
    errores = []
    import contextlib
    with open(os.devnull, "w", encoding="utf-8") as nulo, contextlib.redirect_stdout(nulo):
        obtenidos = [(n, *_ejecutar_matriz(m, s), e, c) for n, m, s, e, c in casos]
    for nombre, res, codigo, esperados, esperado in obtenidos:
        estados = [r["estado"] for r in res]
        if estados != esperados or codigo != esperado:
            errores.append(f"{nombre}: {estados} y salida {codigo}; se esperaba {esperados} y salida {esperado}")
    print(f"  {len(casos)} casos")
    return _informe("contrato-ci", errores)


def _resumen_ci(resultados, codigo):
    """Tabla en Markdown para $GITHUB_STEP_SUMMARY (y la misma información en la consola)."""
    cuenta = {e: sum(r["estado"] == e for r in resultados) for e in ("OK", "ERROR", "OMITIDA")}
    icono = {"OK": "✅", "ERROR": "❌", "OMITIDA": "⏭️"}
    lineas = [f"## {CHECK_CI}: {'superado' if codigo == 0 else 'fallido'}", "",
              f"Superadas: **{cuenta['OK']}** · fallidas: **{cuenta['ERROR']}** · omitidas: **{cuenta['OMITIDA']}**", "",
              "| Comprobación | Obligatoria | Resultado | Motivo | Segundos |", "|---|---|---|---|---:|"]
    for r in resultados:
        lineas.append(f"| `{r['id']}` — {r['que']} | {'sí' if r['obligatoria'] else 'no'} | {icono[r['estado']]} {r['estado']} "
                      f"| {r['motivo'] or '—'} | {r['segundos']:g} |")
    if codigo:
        lineas += ["", "Una obligatoria en ERROR u OMITIDA hace fallar el check: una prueba no ejecutada no cuenta como superada."]
    return "\n".join(lineas) + "\n"


def ci(_=None):
    """La matriz de CI (spec 0085): la misma en local y en GitHub Actions. Sale con 0 solo si todas las
    obligatorias están en OK. Sin credenciales ni datos: las que los necesitan son opcionales y se omiten."""
    print(f"Matriz de CI ({CHECK_CI})")
    resultados, codigo = _ejecutar_matriz(_matriz_ci(), os.environ.get("COMPROBAR_CI_SIMULAR", ""))
    print("\nResultado de la matriz:")
    for r in resultados:
        print(f"  {r['estado']:<8} {r['id']:<16} {'obligatoria' if r['obligatoria'] else 'opcional':<12} {r['motivo']}")
    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen:
        with open(resumen, "a", encoding="utf-8") as f:
            f.write(_resumen_ci(resultados, codigo))
    obligatorias = [r for r in resultados if r["obligatoria"]]
    print(f"ci: {'OK' if codigo == 0 else 'ERROR'} ({sum(r['estado'] == 'OK' for r in obligatorias)}/{len(obligatorias)} obligatorias en OK)")
    return codigo


# ----------------------------------------------------------------------------- entrenamientos (spec 0020)

def entrenamientos(accion=None):
    """Ejecuta cada scripts/entrenamientos/create_*.py con un Garmin falso y la red bloqueada (arnes.py)
    y compara la huella de lo que enviaría con huellas.json. «actualizar» reescribe las huellas."""
    carpeta = ROOT / "scripts" / "entrenamientos"
    arnes, fichero = carpeta / "arnes.py", carpeta / "huellas.json"
    print("Comprobando los scripts de entrenamientos (Garmin falso, red bloqueada)")
    if accion not in (None, "actualizar"):
        return _informe("entrenamientos", [f"opción desconocida «{accion}» (solo «actualizar»)"])
    guardadas = json.loads(fichero.read_text(encoding="utf-8")) if fichero.exists() else {}
    errores, avisos, nuevas = [], [], {}
    for s in sorted(carpeta.glob("create_*.py")):
        try:
            r = subprocess.run([sys.executable, str(arnes), str(s)], capture_output=True, text=True,
                               encoding="utf-8", timeout=60, cwd=ROOT)
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception as e:  # noqa: BLE001
            errores.append(f"{s.name}: el arnés no terminó bien ({type(e).__name__})"); continue
        if res["salida"] != "ok":
            errores.append(f"{s.name}: {res['salida']}"); continue
        nuevas[s.name] = res["huella"]
        if accion == "actualizar":
            continue
        if s.name not in guardadas:
            avisos.append(f"{s.name}: sin huella guardada; si es correcto, ejecuta «comprobar.py entrenamientos actualizar»")
        elif guardadas[s.name] != res["huella"]:
            errores.append(f"{s.name}: envía algo distinto a lo guardado ({res['llamadas']} llamadas). Si el cambio es "
                           "intencionado, «comprobar.py entrenamientos actualizar»")
    for n in sorted(set(guardadas) - set(nuevas)):
        if not (carpeta / n).exists():
            avisos.append(f"huellas.json tiene {n}, que ya no existe")
    if accion == "actualizar" and not errores:
        fichero.write_text(json.dumps(nuevas, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"  huellas.json actualizado ({len(nuevas)} scripts)")
    else:
        print(f"  {len(nuevas)} scripts ejecutados sin tocar Garmin")
    return _informe("entrenamientos", errores, avisos)


# ----------------------------------------------------------------------------- servidor (specs 0058 y 0091)

PRUEBAS_SERVIDOR = ("tests.contract.test_plan_sync.SyncTest", "tests.contract.test_dashboard", "tests.contract.test_openapi")


def servidor(_=None):
    """Las defensas de la API local y de sincronizar: host, origen, cabecera, una sola a la vez y errores sin la salida
    de los programas. Con repositorios en memoria y un ejecutor falso: ni Garmin ni la base."""
    print("Comprobando las defensas de la API y de la sincronización (sin Garmin ni base)")
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": os.pathsep.join([str(ROOT), str(ROOT / "backend")])}
    r = subprocess.run([sys.executable, "-m", "unittest", *PRUEBAS_SERVIDOR], cwd=ROOT / "backend",
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=entorno, timeout=600)
    print("\n".join(r.stderr.strip().splitlines()[-30 if r.returncode else -3:]))
    return _informe("servidor", ["fallan las pruebas de la API local"] if r.returncode else [])


# ----------------------------------------------------------------------------- docs (spec 0023)

def docs(ruta=None):
    """Que docs/ingenieria-inversa.html (escrito a mano) mencione todo lo que hay en el código y las specs cerradas."""
    ruta = Path(ruta) if ruta else ROOT / "docs" / "ingenieria-inversa.html"
    print(f"Comprobando {ruta.name} frente al código")
    if not ruta.exists():
        return _informe("docs", [], [f"no existe {ruta}: se omite la comprobación de la documentación"])
    h = ruta.read_text(encoding="utf-8")
    texto = re.sub(r"<[^>]+>", " ", h)
    codigos = set(re.findall(r"<code>([^<]+)</code>", h))
    errores, avisos = [], []
    faltan = lambda que, lista, dentro: [x for x in lista if x not in dentro]

    # Ficheros de git (salvo specs/), como <code>ruta</code>
    try:
        r = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)
        ficheros = [f for f in r.stdout.splitlines() if f and not f.startswith("specs/")]
        for f in faltan("fichero", ficheros, codigos):
            errores.append(f"falta el fichero {f} en el mapa de ficheros")
    except Exception:
        avisos.append("no se puede ejecutar git: se omite la comprobación de ficheros")

    # Modos de comprobar.py, pestañas, skills, reglas
    cp = (ROOT / "comprobar.py").read_text(encoding="utf-8")
    modos = re.findall(r'"(\w+)"\s*:', re.search(r"modos = \{([^}]*)\}", cp)[1])
    for m in faltan("modo", modos, codigos): errores.append(f"falta el modo «{m}» de comprobar.py")
    tabs = re.findall(r'<button data-t="(\w+)"', (ROOT / "frontend" / "src" / "pages" / "plantilla.html").read_text(encoding="utf-8"))
    for t in faltan("pestaña", tabs, codigos): errores.append(f"falta la pestaña «{t}»")
    skills = sorted(p.name for p in (ROOT / ".claude" / "skills").iterdir() if p.is_dir())
    for s in faltan("skill", skills, texto): errores.append(f"falta el skill «{s}»")
    reglas_md = sorted(p.name for p in (ROOT / ".claude" / "rules").glob("*.md"))
    for s in faltan("regla", reglas_md, texto): errores.append(f"falta la regla «{s}»")

    # Plan: secciones y partes de textos (del backend, sin red); huecos de plantillas
    _backend()
    from app.domain import plan_formato
    for s in faltan("sección", plan_formato.SECCIONES, texto): errores.append(f"falta la sección «{s}» del plan")
    for s in faltan("textos", plan_formato.TEXTOS, texto): errores.append(f"falta la parte «{s}» de los textos del plan")
    for hc in sorted(HUECOS):
        if "{" + hc + "}" not in texto: errores.append(f"falta el hueco «{{{hc}}}» de las plantillas")

    # Specs cerradas: en el historial y en la auditoría
    hist = re.search(r'<ol class="hist">(.*?)</ol>', h, re.S)
    aud = re.search(r'<table class="aud">(.*?)</table>', h, re.S)
    cerradas = sorted(d.name[:4] for d in (ROOT / "specs").glob("0*/")
                      # Los dos formatos de estado, el antiguo y el de Spec Kit (spec 0077, FR-007)
                      if _estado_spec((d / "spec.md").read_text(encoding="utf-8")).startswith("cerrada"))
    for n in cerradas:
        if not hist or f"<b>{n}</b>" not in hist[1]: errores.append(f"la spec {n} no está en el historial")
        if not aud or f"<b>{n}</b>" not in aud[1]: errores.append(f"la spec {n} no está en la auditoría del SDD")

    # Sin recursos externos (las direcciones locales del servidor de serve.py no cuentan)
    # Solo cuenta el uso real (un @import con comillas o url(), o un src= de atributo), no el texto que los nombra
    for m in sorted(set(re.findall(r"https?://[^\s\"'<>]+|\bsrc=|@import\s*(?:url\(|[\"'])", h))):
        if not re.match(r"https?://(127\.0\.0\.1|localhost)[:/]", m):
            errores.append(f"carga o enlaza algo externo: {m}")
    # Alineado con el repositorio (spec 0024): el HTML guardado debe ser exactamente el que genera docs/generar.py
    if ruta.resolve() == (ROOT / "docs" / "ingenieria-inversa.html").resolve() and (ROOT / "docs" / "generar.py").exists():
        import importlib.util
        spec_gen = importlib.util.spec_from_file_location("generar_docs", ROOT / "docs" / "generar.py")
        gen = importlib.util.module_from_spec(spec_gen); spec_gen.loader.exec_module(gen)
        try:
            nuevo = gen.construir()
            if nuevo != h:
                errores.append("el HTML no está alineado con las specs y el código: ejecuta «python docs/generar.py» y vuelve a comprobar")
        except gen.FaltaDato as e:
            errores.append(f"no se puede generar el HTML: {e}")
    print(f"  {len(codigos)} nombres en <code>, {len(cerradas)} specs cerradas")
    return _informe("docs", errores, avisos)


# ----------------------------------------------------------------------------- apk (spec 0032)

CORDOVA_JS = '<script src="cordova.js"></script>'


def html_apk(html):
    """El index.html de la APK: el dashboard tal cual, con cordova.js antes del cierre (botón «atrás» de Android)."""
    assert html.endswith("</body></html>")
    return html[: -len("</body></html>")] + CORDOVA_JS + "</body></html>"


def apk(ruta=None):
    """Comprueba que apk/www/index.html es dashboard.html + cordova.js, sin recursos externos y fuera de git."""
    errores, avisos = [], []
    www = Path(ruta) if ruta else ROOT / "apk" / "www" / "index.html"
    web = ROOT / "dashboard.html"
    if not (ROOT / "apk" / "config.xml").exists():
        errores.append("falta apk/config.xml (proyecto Cordova)")
    if not www.exists():
        errores.append(f"no existe {www.name}: genera el dashboard con backend/app/cli/generar_dashboard.py")
        return _informe("apk", errores)
    h = www.read_text(encoding="utf-8")
    if not web.exists():
        errores.append("no existe dashboard.html")
    elif h != html_apk(web.read_text(encoding="utf-8")):
        errores.append("apk/www/index.html no es el dashboard actual: vuelve a ejecutar backend/app/cli/generar_dashboard.py")
    if h.count(CORDOVA_JS) != 1:
        errores.append("cordova.js debe aparecer una vez")
    if 'name="viewport"' not in h:
        errores.append("falta la etiqueta viewport para móvil")
    # Sin red ni base (spec 0089): la APK no habla con la API ni lleva cadenas de conexión
    if "/api/v1/" in h:
        errores.append("la APK lleva el cliente de la API (/api/v1/): tiene que funcionar sin conexión")
    if re.search(r"postgres(?:ql)?://[^\s\"'<]+@", h):
        errores.append("la APK lleva una cadena de conexión a la base")
    ext = re.findall(r"<(?:script|link|img|iframe)[^>]+(?:src|href)=[\"'](?:https?:)?//[^\"']+", h, re.I)
    for m in ext:
        errores.append(f"recurso externo (la app debe funcionar sin conexión): {m[:80]}")
    try:
        r = subprocess.run(["git", "ls-files", "apk/www", "apk/dist"], cwd=ROOT, capture_output=True, text=True)
        if r.stdout.strip():
            errores.append("hay ficheros con datos personales de la APK en git: " + ", ".join(r.stdout.split()))
    except FileNotFoundError:
        avisos.append("git no está disponible: no se ha comprobado que el www esté fuera del repositorio")
    print(f"  apk/www/index.html: {round(len(h) / 1024)} KB")
    return _informe("apk", errores, avisos)


# ----------------------------------------------------------------------------- android (spec 0033)

def _version_de(fichero):
    """El número de «VERSION = N» de un fichero del proyecto, o None."""
    m = re.search(r"^VERSION = (\d+)", (ROOT / fichero).read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else None


def android(ruta=None):
    """Comprueba android/app/src/main/assets/datos.json: versión que espera la app, apartados completos,
    al día con dashboard.html y fuera de git."""
    errores, avisos = [], []
    base = ROOT / "android"
    f = Path(ruta) if ruta else base / "app" / "src" / "main" / "assets" / "datos.json"
    if not (base / "app" / "build.gradle.kts").exists():
        errores.append("falta android/app/build.gradle.kts (proyecto de la app nativa)")
    if not f.exists():
        errores.append("no existe datos.json: genera el dashboard con backend/app/cli/generar_dashboard.py (necesita Node)")
        return _informe("android", errores)
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return _informe("android", [f"datos.json no es JSON válido: {e.msg}"])
    js = (ROOT / "ui" / "exportar_app.js").read_text(encoding="utf-8")
    kt = base / "app" / "src" / "main" / "java" / "com" / "misentrenamientos" / "nativa" / "datos" / "Datos.kt"
    v_js = re.search(r"const VERSION = (\d+)", js)
    v_kt = re.search(r"const val VERSION_DATOS = (\d+)", kt.read_text(encoding="utf-8")) if kt.exists() else None
    if not (v_js and v_kt) or v_js.group(1) != v_kt.group(1):
        errores.append("la versión de ui/exportar_app.js (VERSION) y la de Datos.kt (VERSION_DATOS) no coinciden")
    elif d.get("version") != int(v_js.group(1)):
        errores.append(f"datos.json es de la versión {d.get('version')}; la app espera {v_js.group(1)}: vuelve a generar")
    if v_js and _version_de("backend/app/services/snapshot_service.py") != v_js.group(1):
        errores.append("la versión de backend/app/services/snapshot_service.py y la de ui/exportar_app.js no coinciden")
    for k in ("generado", "hoy", "agenda", "hechas", "semanas", "carreras", "resumen"):
        if k not in d:
            errores.append(f"falta el apartado «{k}»")
    for i, a in enumerate(d.get("agenda", [])):
        falta = [k for k in ("fecha", "tipo", "titulo", "km", "semana", "color", "pasos") if k not in a]
        if falta:
            errores.append(f"agenda[{i}] sin {', '.join(falta)}")
            break
    if not d.get("agenda"):
        errores.append("la agenda está vacía")
    if d.get("resumen") is None:
        avisos.append("sin Resumen del entrenador (coach.py falló al generar)")
    web = ROOT / "dashboard.html"
    if web.exists() and f.stat().st_mtime + 120 < web.stat().st_mtime:
        errores.append("datos.json es más antiguo que dashboard.html: la exportación ha fallado en la última generación")
    texto = f.read_text(encoding="utf-8")
    if re.search(r"https?://", texto):
        avisos.append("datos.json contiene direcciones web (la app no las abre: no tiene permiso de Internet)")
    try:
        r = subprocess.run(["git", "ls-files", "android/app/src/main/assets", "android/dist"], cwd=ROOT, capture_output=True, text=True)
        if r.stdout.strip():
            errores.append("hay datos personales de la app nativa en git: " + ", ".join(r.stdout.split()))
    except FileNotFoundError:
        avisos.append("git no está disponible: no se ha comprobado que datos.json esté fuera del repositorio")
    print(f"  datos.json: {len(d.get('agenda', []))} días, {sum(len(v) for v in d.get('hechas', {}).values())} actividades, {round(len(texto) / 1024)} KB")
    _paridad(base, errores, avisos)
    return _informe("android", errores, avisos)


def tarjetas_dashboard(raiz=None):
    """[(función, título)] de cada tarjeta del dashboard: <h2> con texto fijo, en frontend/src/ y ui/*.js (specs 0034, 0089 y 0091)."""
    raiz = Path(raiz) if raiz else ROOT
    codigo = [*sorted((raiz / "frontend" / "src").rglob("*.js")), *sorted((raiz / "ui").glob("*.js"))]
    src = "\n".join(p.read_text(encoding="utf-8") for p in codigo)
    fn, pares = None, []
    for linea in src.split("\n"):
        m = re.match(r"\s*(?:async\s+)?function (\w+)\(", linea)
        if m:
            fn = m.group(1)
        for t in re.findall(r"<h2[^>]*>([^<$]+)", linea):
            t = re.sub(r"\s*[·:(].*$", "", t).strip()
            if t and (fn, t) not in pares:
                pares.append((fn, t))
    return pares


def _paridad(base, errores, avisos):
    """Igualdad entre el dashboard y la app nativa (spec 0034): cada tarjeta del dashboard está en android/paridad.json,
    y cada una marcada «hecha» aparece en su fichero Kotlin."""
    f = base / "paridad.json"
    if not f.exists():
        errores.append("falta android/paridad.json (lista de tarjetas del dashboard en la app nativa)")
        return
    lista = json.loads(f.read_text(encoding="utf-8")).get("tarjetas", [])
    conocidas = {(e.get("funcion"), e.get("titulo")) for e in lista}
    for fn, t in tarjetas_dashboard(base.parent):
        if (fn, t) not in conocidas:
            errores.append(f"tarjeta del dashboard sin llevar a la app nativa: «{t}» ({fn}). Añádela a la app y a android/paridad.json")
    ui = base / "app" / "src" / "main" / "java" / "com" / "misentrenamientos" / "nativa" / "ui"
    pend = []
    for e in lista:
        if e.get("estado") == "hecha":
            kt = ui / e.get("kotlin", "")
            if not e.get("kotlin") or not kt.is_file() or e["titulo"] not in kt.read_text(encoding="utf-8"):
                errores.append(f"«{e['titulo']}» está como hecha pero no aparece en {e.get('kotlin') or '(sin fichero)'}")
        elif e.get("estado") == "pendiente":
            pend.append(f"{e.get('seccion')}: {e['titulo']}")
        else:
            errores.append(f"«{e.get('titulo')}» con estado desconocido: {e.get('estado')}")
    if pend:
        avisos.append(f"{len(pend)} tarjetas del dashboard aún no están en la app nativa: " + ", ".join(pend))
    print(f"  igualdad: {len(lista) - len(pend)} de {len(lista)} tarjetas en la app nativa")


# ----------------------------------------------------------------------------- connectiq (spec 0059)

RELOJ_MAX_BYTES = 24_000  # tamaño máximo de cada JSON del reloj; backend/app/cli/generar_dashboard.py avisa con el mismo límite
RELOJ_FUENTES = ("App.mc", "Datos.mc", "Fechas.mc", "Pantallas.mc", "VistaRapida.mc", "VistaTexto.mc")
RELOJ_CLAVES_PROHIBIDAS = {"peso", "weight", "kg", "actividades", "hechas", "lista", "detalle"}


def _claves(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from _claves(v)
    elif isinstance(o, list):
        for v in o:
            yield from _claves(v)


def _hay_nulos(o):
    if o is None:
        return True
    if isinstance(o, dict):
        return any(_hay_nulos(v) for v in o.values())
    return isinstance(o, list) and any(_hay_nulos(v) for v in o)


def connectiq(carpeta=None):
    """Comprueba la app del reloj: ficheros, manifiesto (watch-app, fr255, sin permisos), que el código no use red
    ni escriba nada, y que sus datos tengan el formato esperado, no lleven peso ni actividades y estén fuera de git."""
    base = Path(carpeta) if carpeta else ROOT / "connectiq"
    print(f"Comprobando la app del reloj en {base.name}/")
    errores, avisos = [], []
    for f in ("manifest.xml", "monkey.jungle", "compilar.ps1", "README.md", "resources/datos.xml",
              "resources/strings/strings.xml", "resources/drawables/drawables.xml", "resources/drawables/icono.png",
              *(f"source/{x}" for x in RELOJ_FUENTES)):
        if not (base / f).exists():
            errores.append(f"falta connectiq/{f}")
    man = base / "manifest.xml"
    if man.exists():
        m = man.read_text(encoding="utf-8")
        if 'type="watch-app"' not in m:
            errores.append("manifest.xml: la app debe ser de tipo watch-app")
        for p in ("fr255", "fr255m"):
            if f'<iq:product id="{p}"/>' not in m:
                errores.append(f"manifest.xml: falta el producto {p}")
        if "<iq:uses-permission" in m:
            errores.append("manifest.xml: la app no debe pedir permisos (ni red ni escritura)")
    for f in sorted((base / "source").glob("*.mc")):
        codigo = f.read_text(encoding="utf-8")
        for prohibido in ("Toybox.Communications", "makeWebRequest", "Toybox.ActivityRecording", "Toybox.Fit"):
            if prohibido in codigo:
                errores.append(f"{f.name} usa {prohibido}: la app no usa red ni graba ni escribe nada")
    xml = base / "resources" / "datos.xml"
    ficheros = re.findall(r'filename="([^"]+)"', xml.read_text(encoding="utf-8")) if xml.exists() else []
    hechos, total = 0, 0
    for nombre in ficheros:
        f = xml.parent / nombre
        if not f.exists():
            avisos.append(f"falta {nombre}: genera el dashboard con backend/app/cli/generar_dashboard.py antes de compilar el reloj")
            continue
        texto = f.read_text(encoding="utf-8")
        total += len(texto.encode("utf-8"))
        if len(texto.encode("utf-8")) > RELOJ_MAX_BYTES:
            errores.append(f"{nombre} ocupa {len(texto.encode('utf-8'))} bytes (máximo {RELOJ_MAX_BYTES}): puede no caber en el reloj")
        try:
            d = json.loads(texto)
        except json.JSONDecodeError as e:
            errores.append(f"{nombre} no es JSON válido: {e.msg}")
            continue
        malas = sorted(set(_claves(d)) & RELOJ_CLAVES_PROHIBIDAS)
        if malas:
            errores.append(f"{nombre} lleva datos que no deben ir al reloj: {', '.join(malas)}")
        if _hay_nulos(d):
            errores.append(f"{nombre} tiene valores nulos: la app espera que falte la clave")
        nombre_base = Path(nombre).stem
        if nombre_base == "hoy" and not ("l" in d and isinstance(d.get("d"), list)):
            errores.append("hoy.json sin «l» o «d»")
        elif nombre_base == "reloj" and [k for k in ("v", "gen", "l", "sem", "car", "forma") if k not in d]:
            errores.append("reloj.json sin " + ", ".join(k for k in ("v", "gen", "l", "sem", "car", "forma") if k not in d))
        elif nombre_base == "reloj" and str(d["v"]) != _version_de("backend/app/services/watch_snapshot.py"):
            errores.append(f"reloj.json es de la versión {d['v']}: vuelve a generar")
        elif nombre_base.startswith("sem"):
            for dia in d.get("dias", []):
                falta = [k for k in ("f", "t", "ti", "km", "w", "h", "c", "p") if k not in dia]
                if falta:
                    errores.append(f"{nombre}: día sin {', '.join(falta)}")
                    break
            hechos += len(d.get("dias", []))
    try:
        r = subprocess.run(["git", "ls-files", "connectiq/resources/jsonData", "connectiq/bin", "*.prg", "*.der", "*.pem", "*.iq"],
                           cwd=base.parent, capture_output=True, text=True)
        if r.stdout.strip():
            errores.append("hay datos, compilados o claves del reloj en git: " + ", ".join(r.stdout.split()))
    except FileNotFoundError:
        avisos.append("git no está disponible: no se ha comprobado que los datos del reloj estén fuera del repositorio")
    print(f"  {len(ficheros)} ficheros de datos, {hechos} días del plan, {round(total / 1024, 1)} KB")
    return _informe("connectiq", errores, avisos)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    modos = {"dashboard": dashboard, "specs": specs, "plan": plan, "navegador": navegador, "reglas": reglas, "entrenamientos": entrenamientos, "docs": docs, "apk": apk, "android": android, "servidor": servidor, "connectiq": connectiq, "coherencia": coherencia, "git": git, "comparar": comparar, "transferencia": transferencia, "ci": ci, "auditoria": auditoria, "topologia": topologia, "contrato": contrato}
    if len(sys.argv) < 2 or sys.argv[1] not in modos:
        sys.exit(__doc__)
    args = sys.argv[2:4] if sys.argv[1] == "auditoria" else sys.argv[2:3]   # auditoria admite el commit objetivo
    sys.exit(modos[sys.argv[1]](*args))
