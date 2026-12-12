"""Genera docs/ingenieria-inversa.html desde el repositorio (specs 0022 y 0024).

Uso:  .venv\\Scripts\\python.exe docs\\generar.py

- Texto y diagramas escritos a mano: docs/fuente/cuerpo.html y docs/fuente/diagramas.svg.
- Descripción de cada fichero: docs/fuente/ficheros.json. Resumen de cada spec: docs/fuente/historial.json.
- Veredicto de cada criterio de cada spec: docs/criterios.md (registro vivo; cada spec nueva añade los suyos al cerrar).
- Lo demás sale del propio repositorio: git (ficheros y commits), specs/, comprobar.py, backend/, plan.json,
  .claude/skills y .claude/rules.

Es determinista: con el mismo repositorio da el mismo fichero byte a byte. `comprobar.py docs` llama a construir() y
compara el resultado con docs/ingenieria-inversa.html; si no coinciden, la spec no se puede cerrar.
No lee data/ ni dashboard.html: el documento no lleva datos personales.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FUENTE = DOCS / "fuente"
SALIDA = DOCS / "ingenieria-inversa.html"


class FaltaDato(Exception):
    """Falta algo que hay que escribir a mano (una descripción, un resumen o un criterio)."""


def _leer(p):
    p = ROOT / p
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _e(s):
    return html.escape(s, quote=False)


def md(s):
    """Markdown mínimo: `código` y **negrita**."""
    s = _e(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)


def tabla(cab, filas, cls=""):
    h = "".join(f"<th>{md(c)}</th>" for c in cab)
    b = "".join("<tr>" + "".join(f"<td>{c if c.startswith('<') else md(c)}</td>" for c in f) + "</tr>" for f in filas)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def _git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else ""


def ficheros_del_proyecto():
    """En git y también los nuevos aún sin añadir (no ignorados): así el resultado no cambia al hacer el commit."""
    fs = set(_git("ls-files").splitlines()) | set(_git("ls-files", "--others", "--exclude-standard").splitlines())
    return sorted(f for f in fs if f and not f.startswith("specs/"))


# ----------------------------------------------------------------------------- histórico de git (spec 0036)

HTML_REL = "docs/ingenieria-inversa.html"


def specs_citadas(titulo):
    """Specs que cita el título de un commit: «spec 0035», «specs 0032 y 0033», «specs 0025, 0026 y 0027»."""
    out = []
    for m in re.finditer(r"\bspecs? ((?:\d{4}(?:, | y )?)+)", titulo):
        out += re.findall(r"\d{4}", m.group(1))
    return out


def ref_historico():
    """Hasta qué commit se lista el histórico. El HTML no puede contener el hash del commit que lo guarda, así que:
    si el HTML tiene cambios sin subir (se acaba de generar), HEAD; si no, el anterior al último commit que lo tocó.
    Así comprobar.py docs da lo mismo antes y después de hacer commit."""
    if _git("status", "--porcelain", "--", HTML_REL).strip():
        return "HEAD"
    ult = _git("log", "-1", "--format=%H", "--", HTML_REL).strip()
    return f"{ult}^" if ult else "HEAD"


def commits(ref):
    """[(hash corto, fecha, título, ficheros, +líneas, −líneas)] del más reciente al más antiguo. Sin autor ni correo."""
    txt = _git("log", ref, "--format=%x1e%h%x1f%ad%x1f%s", "--date=short", "--shortstat")
    out = []
    for bloque in txt.split("\x1e")[1:]:
        cab, _, resto = bloque.partition("\n")
        h, fecha, tit = cab.split("\x1f", 2)
        num = lambda pat: int(m.group(1)) if (m := re.search(pat, resto)) else 0
        out.append((h, fecha, tit, num(r"(\d+) files? changed"), num(r"(\d+) insertions?"), num(r"(\d+) deletions?")))
    return out


def historico_git(ref, lista):
    C = commits(ref)
    if not C:
        return ({"{{GIT_N}}": "0", "{{GIT_SPEC}}": "0", "{{GIT_SIN}}": "0", "{{GIT_OTROS}}": "0", "{{GIT_DESDE}}": "–", "{{GIT_HASTA}}": "–"},
                '<div class="aviso">No hay historial de git disponible.</div>')
    con = [c for c in C if specs_citadas(c[2])]
    sin = [c for c in C if "sin spec" in c[2].lower()]
    por = {}
    for c in C:
        for n in specs_citadas(c[2]):
            por.setdefault(n, []).append(c[0])
    enlace = lambda n: f'<a href="#h-{n}">{n}</a>'
    filas = []
    for h, fecha, tit, nf, mas, menos in C:
        sp = specs_citadas(tit)
        etiqueta = ", ".join(enlace(n) for n in sp) if sp else ("sin spec" if "sin spec" in tit.lower() else "–")
        filas.append([f"<code>{h}</code>", fecha, html.escape(tit), etiqueta, f"{nf} · +{mas} −{menos}"])
    tabla_git = tabla(["Commit", "Fecha", "Título", "Spec", "Ficheros · líneas"], filas)
    cerradas = [n for n, d, st, est in lista if est.startswith("cerrada")]
    sin_commit = [n for n in cerradas if n not in por]
    cruce = ('<p><b>Specs cerradas sin ningún commit que las cite:</b> ' +
             (", ".join(enlace(n) for n in sin_commit) if sin_commit else "ninguna") + ".</p>" +
             '<p><b>Commits por spec:</b> ' + " · ".join(f"{enlace(n)} {len(v)}" for n, v in sorted(por.items())) + ".</p>")
    datos = {"{{GIT_N}}": str(len(C)), "{{GIT_SPEC}}": str(len(con)), "{{GIT_SIN}}": str(len(sin)),
             "{{GIT_OTROS}}": str(len(C) - len(con) - len(sin)), "{{GIT_DESDE}}": C[-1][1], "{{GIT_HASTA}}": C[0][1]}
    return datos, cruce + tabla_git


# ----------------------------------------------------------------------------- specs y criterios

def specs():
    """[(número, carpeta, texto de spec.md, estado)] de todas las specs numeradas."""
    out = []
    for d in sorted((ROOT / "specs").glob("0*/")):
        st = (d / "spec.md").read_text(encoding="utf-8") if (d / "spec.md").exists() else ""
        # «**Estado:** x» en el SDD antiguo y «**Estado**: x» en la plantilla de Spec Kit (spec 0076)
        est = (re.search(r"\*\*Estado(?::\*\*|\*\*:)\s*([^\n(]+)", st) or [None, "?"])[1].strip()
        out.append((d.name[:4], d, st, est))
    return out


def criterios_de(st):
    """Criterios de un spec.md: [(id, texto)]. Las líneas siguientes con sangría forman parte del criterio.

    SDD antiguo: «- [x] CA1 — …». Spec Kit (spec 0076): los criterios de éxito «- **SC-001**: …»."""
    out, actual = [], None
    for l in st.splitlines():
        m = re.match(r"- \[[ x]\] (CA[\w-]*) — (.*)", l) or re.match(r"- \*\*(SC-\d+)\*\*:\s*(.*)", l)
        if m:
            actual = [m[1], m[2]]; out.append(actual)
        elif actual and re.match(r"\s{2,}\S", l):
            actual[1] += " " + l.strip()
        elif not l.strip() or l.startswith("#") or l.startswith("- "):
            actual = None
    return [(a, b) for a, b in out]


def registro_criterios():
    """docs/criterios.md → {(spec, CA): (veredicto, prueba)}."""
    t = _leer("docs/criterios.md")
    reg = {}
    for l in t.splitlines():
        m = re.match(r"\|\s*(\d{4})\s*\|\s*(CA[\w-]*|SC-\d+)\s*\|[^|]*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", l)
        if m:
            reg[(m[1], m[2])] = (m[3], m[4])
    return reg


VEREDICTOS = ("Cumple", "Cumple, ampliado por", "Histórico", "No cumple → corregido", "No cumple → backlog")


def tipo_veredicto(v):
    for t in VEREDICTOS:
        if v.startswith(t):
            return t
    return None


# ----------------------------------------------------------------------------- auditoría por spec (spec 0022)

def auditoria(lista, reg):
    leer = _leer
    # el código del dashboard: la página, ui/ y, desde la spec 0091, todo el backend
    bd = "\n".join(p.read_text(encoding="utf-8") for p in [*sorted((ROOT / "ui").glob("*.js")),
                   *sorted(f for f in (ROOT / "frontend" / "src").rglob("*.*") if f.suffix != ".woff2"), *sorted((ROOT / "backend" / "app").rglob("*.py"))])
    co, cp = leer("backend/app/domain/calculations/resumen.py"), leer("comprobar.py")
    plan, arq, chg = leer("backend/app/domain/plan_formato.py"), leer("ARQUITECTURA.md"), leer("CHANGELOG.md")
    pymd, sdd = leer(".claude/rules/python.md"), leer(".claude/rules/sdd.md")
    citadas = {n for t in _git("log", "--format=%s").splitlines() for n in specs_citadas(t)}
    prueba = {  # una prueba concreta en el código de lo que entregó cada spec; para las nuevas basta su registro de criterios
     "0001": ("al menos 7 reglas en .claude/rules", lambda: len(list((ROOT / ".claude/rules").glob("*.md"))) >= 7),
     "0002": ("scripts de referencia con --ejecutar", lambda: all("proteger(" in p.read_text(encoding="utf-8") for p in (ROOT / "scripts/entrenamientos").glob("create_*.py"))),
     "0003": ("sustituida por 0004 (sin entregable propio)", lambda: True),
     "0004": ("plantilla de tareas con columna Backlog", lambda: "| Backlog |" in leer("specs/_plantilla/tareas.md")),
     "0005": ("comprobar.py dashboard y specs", lambda: "def dashboard(" in cp and "def specs(" in cp),
     "0006": ("plan como datos y cargar_plan()", lambda: bool(plan) and "def construir(" in bd),
     "0007": ("PL.health y PL.stats con nombre", lambda: "bb_despertar" in bd and "kcal_activas" in bd),
     "0008": ("variables --ok/--warn/--bad/--neutral", lambda: all(v in bd for v in ("--ok", "--warn", "--bad", "--neutral"))),
     "0009": ("fN/fR con coma y _n en coach.py", lambda: "const fN=" in bd and "def _n(" in co),
     "0010": ("comprobar.py plan", lambda: "def plan(" in cp and "def es_valido(" in bd),
     "0011": ("python.md lista ficheros por nombre", lambda: '"backend/**/*.py"' in pymd and '"**/*.py"' not in pymd.split("---")[1]),
     "0012": ("garmin_comun.py usado por los scripts", lambda: (ROOT / "scripts/entrenamientos/garmin_comun.py").exists()),
     "0013": ("textos de sesión en el plan (TS)", lambda: '"sesiones"' in plan and "TS=TX.sesiones" in bd),
     "0014": ("semanas y carreras con nombre", lambda: '"lunes"' in plan and "w.lunes" in bd and 'w["lunes"]' in co),
     "0015": ("lt/vo2/pred/peso con nombre", lambda: '"velocidad"' in bd and "a.valor" in bd and 'p["media"]' in co),
     "0016": ("comprobación en navegador (retirada en la spec 0095; la cubre Playwright)", lambda: "def retirado(" in cp),
     "0017": ("eje de sueño con marcas redondas (en la web de React, las de ECharts)", lambda: "Horas de sueño" in leer("frontend/src/features/forma/Diario.tsx")),
     "0018": ("tarjetas de Plan desde TX", lambda: "TX.ritmos.map(" in bd and '"claves"' in plan),
     "0019": ("plantillas TPL/FR y frases", lambda: "TPL=(" in bd and '"frases"' in plan and "HUECOS" in cp),
     "0020": ("reglas y entrenamientos (el tema oscuro lo cubre Playwright, spec 0095)", lambda: "def reglas(" in cp and "def entrenamientos(" in cp),
     "0021": ("scripts/material con --ejecutar y en git", lambda: "--ejecutar" in leer("scripts/material/assign_novablast.py")),
     "0022": ("docs/ingenieria-inversa.html con la auditoría", lambda: (DOCS / "fuente/cuerpo.html").exists()),
     "0023": ("comprobar.py docs, también desde specs", lambda: "def docs(" in cp and "docs(carpeta.parent" in cp),
     "0024": ("docs/generar.py y criterios alineados", lambda: (DOCS / "generar.py").exists() and "construir" in cp),
    }
    terminadas = [s for s in lista if re.match(r"(cerrada|sustituida)", s[3])]
    ultima = max(n for n, *_ in lista)
    res = []
    for n, d, st, est in terminadas:
        sust = est.startswith("sustituida")
        speckit = (d / "tasks.md").exists()  # Spec Kit desde la spec 0077 (spec 0076)
        nombre_tareas = "tasks.md" if speckit else "tareas.md"
        tt = (d / nombre_tareas).read_text(encoding="utf-8") if (d / nombre_tareas).exists() else ""
        filas = [l for l in tt.splitlines() if re.match(r"\| T\d", l)]
        f = {
         "ficheros": all((d / x).exists() for x in (("spec.md", "plan.md", "tasks.md") if speckit else ("spec.md", "tareas.md", "backlog.md"))),
         "estado": True,
         "criterios": sust or "- [ ] " not in st,
         "tareas": sust or (not re.search(r"^\s*- \[ \] T\d", tt, re.M) if speckit else all(l.rstrip().endswith("| hecha |") for l in filas)),
         "changelog": sust or f"spec {n}" in chg,
         # la spec que se está cerrando aún no tiene commit: cuenta como bien (va en el commit de cierre)
         "commit": n in citadas or n == ultima,
         "arquitectura": True if n == "0003" else ("en curso (spec" in sdd and "No hay backlog global" in sdd) if n == "0004"
                         else bool(re.search(r"specs? [\d, y]*\b" + n + r"\b", arq)),
        }
        nom, fn = prueba.get(n, ("según su registro de criterios", lambda: True))
        cs = [c for c, _ in criterios_de(st)]
        f["codigo"] = bool(fn()) and not any(tipo_veredicto(reg.get((n, c), ("", ""))[0]) == "No cumple → backlog" for c in cs)
        res.append({"spec": n, "estado_txt": est, "prueba": nom, **f})
    return res


# ----------------------------------------------------------------------------- construir

def construir(ref=None):
    ref = ref or ref_historico()
    lista = specs()
    reg = registro_criterios()
    fich = json.loads((FUENTE / "ficheros.json").read_text(encoding="utf-8"))
    hist = json.loads((FUENTE / "historial.json").read_text(encoding="utf-8"))
    proyecto = ficheros_del_proyecto()

    # Mapa de ficheros: reglas y skills se describen solos; el resto, en ficheros.json
    que = dict(fich)
    for f in proyecto:
        if f.startswith(".claude/rules/"):
            que[f] = {"grupo": "Claude", "que": f"Regla `{Path(f).stem}` (ver la sección 11).", "cuando": "Automática"}
        if f.startswith("frontend/tests/visual/referencias/"):
            que[f] = {"grupo": "Pruebas", "que": f"Captura de referencia `{Path(f).stem}` con datos inventados (spec 0093).", "cuando": "Al comparar la interfaz"}
        if f.startswith(".claude/skills/"):
            que[f] = {"grupo": "Claude", "que": f"Skill `{Path(f).parent.name}` (ver la sección 11).", "cuando": "Cuando encaja la petición"}
        # Spec Kit (spec 0076): lo que trae de serie se describe solo; lo que cambia el proyecto va en ficheros.json
        if f.startswith(".specify/") and f not in fich:
            que[f] = {"grupo": "Claude", "que": "Fichero de Spec Kit tal como lo instala `specify init` (sin cambios del proyecto).", "cuando": "Con los comandos `/speckit-*`"}
    falta = [f for f in proyecto if f not in que]
    if falta:
        raise FaltaDato("falta la descripción de " + ", ".join(falta) + " en docs/fuente/ficheros.json")
    orden = ["Descarga", "Base de datos", "Plan", "Backend", "Frontend", "Dashboard", "APK", "App nativa", "Reloj", "Comprobación", "Pruebas", "Escritura en Garmin", "Lanzador", "Claude", "Documentación", "Configuración"]
    filas_mapa = sorted(((que[f]["grupo"], f) for f in proyecto), key=lambda x: (orden.index(x[0]), x[1]))
    mapa = tabla(["Grupo", "Fichero", "Qué hace", "Cuándo"],
                 [[g, f"<code>{_e(f)}</code>", que[f]["que"], que[f]["cuando"]] for g, f in filas_mapa])

    # Historial: un resumen por spec terminada
    terminadas = [n for n, _, _, est in lista if re.match(r"(cerrada|sustituida)", est)]
    falta = [n for n in terminadas if n not in hist]
    if falta:
        raise FaltaDato("falta el resumen de la spec " + ", ".join(falta) + " en docs/fuente/historial.json")
    historial = '<ol class="hist">' + "".join(f"<li id=\"h-{n}\"><b>{n}</b> {md(hist[n])}</li>" for n in terminadas) + "</ol>"
    git_datos, git_html = historico_git(ref, lista)  # spec 0036

    # Auditoría por spec
    aud = auditoria(lista, reg)
    K = [("ficheros", "3 ficheros"), ("estado", "Estado final"), ("criterios", "Criterios"), ("tareas", "Tareas"),
         ("changelog", "Changelog"), ("commit", "Commit"), ("arquitectura", "Documentado"), ("codigo", "En el código")]
    ok = lambda v: '<span class="ok">✓</span>' if v else '<span class="bad">✗</span>'
    auditoria_html = tabla(["Spec", "Estado"] + [n for _, n in K] + ["Prueba en el código"],
                           [[f"<b>{s['spec']}</b>", _e(s["estado_txt"])] + [ok(s[k]) for k, _ in K] + [md(s["prueba"])] for s in aud], "aud")
    perfectas = sum(all(s[k] for k, _ in K) for s in aud)

    # Criterios: desplegable por spec con el veredicto de cada uno
    cuenta = {t: 0 for t in VEREDICTOS}
    sin = []
    bloques = []
    for n, d, st, est in lista:
        if not re.match(r"(cerrada|sustituida)", est):
            continue
        filas = []
        for c, texto in criterios_de(st):
            v, p = reg.get((n, c), ("", ""))
            t = tipo_veredicto(v)
            if not t:
                sin.append(f"{n}/{c}"); continue
            cuenta[t] += 1
            cls = "bad" if t == "No cumple → backlog" else "ok"
            filas.append([f"<b>{c}</b>", md(texto[:220] + ("…" if len(texto) > 220 else "")), f'<span class="{cls}">{_e(v)}</span>', md(p)])
        n_crit = len(criterios_de(st))
        bloques.append(f'<details><summary><b>{n}</b> · {n_crit} criterios</summary>'
                       + tabla(["CA", "Criterio", "Veredicto", "Prueba"], filas, "crit") + "</details>")
    if sin:
        raise FaltaDato("faltan en docs/criterios.md los criterios " + ", ".join(sin[:12]) + ("…" if len(sin) > 12 else ""))
    total_crit = sum(cuenta.values())
    recuento = "".join(f"<div><b>{v}</b><span>{_e(k)}</span></div>" for k, v in cuenta.items())
    criterios_html = '<div class="kpis">' + recuento + "</div>" + "".join(bloques)

    # Datos del código
    cp = _leer("comprobar.py")
    modos = re.findall(r'"(\w+)"\s*:', re.search(r"modos = \{([^}]*)\}", cp)[1])
    huecos = sorted(re.search(r"HUECOS = \{([^}]*)\}", _leer("backend/app/domain/plan_validacion.py"))[1].replace('"', "").replace(" ", "").split(","))
    forma = _leer("backend/app/domain/plan_formato.py")
    secciones, textos_plan = (re.findall(r'"(\w+)"', re.search(nombre + r" = \(([^)]*)\)", forma)[1])
                              for nombre in ("SECCIONES", "TEXTOS"))
    skills = sorted(p.name for p in ((ROOT / ".claude/skills").iterdir() if (ROOT / ".claude/skills").is_dir() else []) if p.is_dir())
    desc_sk = {s: re.search(r"description: (.+)", (ROOT / ".claude/skills" / s / "SKILL.md").read_text(encoding="utf-8"))[1]
               .split(". Úsalo")[0].split(". Escribe")[0] for s in skills}
    reglas = sorted((ROOT / ".claude/rules").glob("*.md"))
    desc_rg = json.loads((FUENTE / "reglas.json").read_text(encoding="utf-8"))

    def paths_regla(p):
        m = re.match(r"---\n(.*?)\n---", p.read_text(encoding="utf-8"), re.S)
        return ", ".join(f"`{x}`" for x in re.findall(r'-\s*"([^"]+)"', m[1])) if m else "**siempre**"
    falta = [p.stem for p in reglas if p.stem not in desc_rg]
    if falta:
        raise FaltaDato("falta la descripción de la regla " + ", ".join(falta) + " en docs/fuente/reglas.json")
    tab_reglas = tabla(["Regla", "Se aplica a", "Qué cubre"], [[f"`{p.name}`", paths_regla(p), desc_rg[p.stem]] for p in reglas])
    tab_skills = tabla(["Skill", "Para qué"], [[f"`{s}`", desc_sk[s] + "."] for s in skills])
    tabs = re.findall(r"ruta: '(\w+)', nombre: '([^']+)'", _leer("frontend/src/app/tabs.ts"))
    render = json.loads((FUENTE / "pestanas.json").read_text(encoding="utf-8"))
    falta = [t for t, _ in tabs if t not in render]
    if falta:
        raise FaltaDato("falta la descripción de la pestaña " + ", ".join(falta) + " en docs/fuente/pestanas.json")
    tab_tabs = tabla(["Ruta", "Pestaña", "Componente", "Qué muestra"], [[f"`{t}`", n, f"`{render[t][0]}`", render[t][1]] for t, n in tabs])

    # Backlog de todas las specs
    estados = {}
    for b in sorted((ROOT / "specs").glob("0*/backlog.md")):
        for l in b.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\| B\d+ \|.*\| ([^|]+) \|\s*$", l)
            if m:
                e = m[1].strip().split(" ")[0]
                estados[e] = estados.get(e, 0) + 1

    # Fecha del documento: la de la spec más reciente (determinista)
    fechas = sorted(re.findall(r"\*\*Fecha:\*\*\s*(\d{4}-\d\d-\d\d)", "\n".join(st for _, _, st, _ in lista)))
    a, m_, dd = fechas[-1].split("-")
    ultima = max(terminadas)

    cuerpo = (FUENTE / "cuerpo.html").read_text(encoding="utf-8")
    svg = (FUENTE / "diagramas.svg").read_text(encoding="utf-8")
    code = lambda s: f"<code>{_e(s)}</code>"
    valores = {
        "{{MAPA}}": mapa, "{{GIT}}": git_html, **git_datos, "{{AUDITORIA}}": auditoria_html, "{{HISTORIAL}}": historial, "{{REGLAS}}": tab_reglas,
        "{{SKILLS}}": tab_skills, "{{PESTANAS}}": tab_tabs, "{{CRITERIOS}}": criterios_html,
        "{{HUECOS}}": ", ".join(f"<code>{{{h}}}</code>" for h in huecos),
        "{{SECCIONES_PLAN}}": ", ".join(code(s) for s in secciones),
        "{{TEXTOS}}": ", ".join(code(s) for s in textos_plan), "{{MODOS}}": ", ".join(code(m) for m in modos),
        "{{N_MODOS}}": str(len(modos)), "{{N_FICHEROS}}": str(len(proyecto)), "{{FECHA}}": f"{dd}/{m_}/{a}",
        "{{ULTIMA_SPEC}}": ultima, "{{AUD_TOTAL}}": str(len(aud)), "{{AUD_OK}}": str(perfectas),
        "{{BK_HECHO}}": str(estados.get("hecho", 0)), "{{BK_DESC}}": str(estados.get("descartado", 0)),
        "{{BK_PEND}}": str(estados.get("pendiente", 0) + estados.get("en", 0)),
        "{{N_SKILLS}}": str(len(skills)), "{{N_REGLAS}}": str(len(reglas)), "{{N_CRITERIOS}}": str(total_crit),
    }
    for k, v in valores.items():
        cuerpo = cuerpo.replace(k, v)
    for m in re.findall(r"\{\{SVG:(\w+)\}\}", cuerpo):
        s = re.search(r"<!--" + m + r"-->(.*?)<!--/" + m + r"-->", svg, re.S)
        if not s:
            raise FaltaDato(f"falta el diagrama «{m}» en docs/fuente/diagramas.svg")
        bloque = s[1].strip()
        mk = re.search(r'marker id="(fl\d)"', bloque)[1]
        bloque = bloque.replace('<g class="flecha">', f'<g class="flecha" marker-end="url(#{mk})">')
        cuerpo = cuerpo.replace("{{SVG:" + m + "}}", '<figure class="diag">' + bloque + "</figure>")
    resto = re.findall(r"\{\{[^}]+\}\}", cuerpo)
    if resto:
        raise FaltaDato("marcadores sin valor en docs/fuente/cuerpo.html: " + ", ".join(sorted(set(resto))))
    return cuerpo


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    try:
        h = construir("HEAD")
    except FaltaDato as e:
        sys.exit(f"No se ha generado: {e}")
    SALIDA.write_text(h, encoding="utf-8")
    print(f"{SALIDA.relative_to(ROOT)} generado ({len(h) // 1024} KB)")
