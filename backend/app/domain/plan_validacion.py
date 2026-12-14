"""Validación del formato del plan (spec 0010; en el dominio desde la spec 0096, P3-B).

Función pura: recibe el plan y las referencias que salen del código del dashboard (tipos de día y claves de textos) y
devuelve los errores y avisos. No imprime, no lee ficheros ni toca la ruta de importación: `comprobar.py plan` y el
repositorio del plan la usan igual."""
import json
import re
from datetime import date, timedelta
from typing import NamedTuple

# Variantes de clase funcional (`fv`). Se usan en `dayPlan()` y `steps()` de ui/plan.js (spec 0033).
VARIANTES_FV = {"full", "soft", "up", "gap", "strong19"}
CAMPOS_DIA = {"t", "label", "km", "w", "st", "fv", "nota", "orig"}  # «orig»: antes de recalcular (0103)
CAMPOS_CARRERA = ("fecha", "nombre", "distancia", "provisional")


class Resultado(NamedTuple):
    errores: list
    avisos: list
    resumen: str


def _fecha(v):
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


def _textos(tx, errores, usadas_ts, usadas_tf, origen):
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
        usadas = usadas_ts
        if not usadas:
            errores.append(f"no se encuentra ningún TS.nombre en {origen}: no se pueden comprobar las sesiones")
        for k in sorted(usadas - set(s)):
            errores.append(f"textos.sesiones: falta «{k}», que usa el dashboard (la ficha de ese día saldría vacía)")
    elif "sesiones" in tx:
        errores.append("textos.sesiones: debe ser un objeto {nombre: pasos}")
    # Frases y huecos de las plantillas (spec 0019)
    fr = tx.get("frases")
    if isinstance(fr, dict):
        for k, v in fr.items():
            if not isinstance(v, str): errores.append(f"textos.frases.{k}: debe ser texto")
        for k in sorted(usadas_tf - set(fr)):
            errores.append(f"textos.frases: falta «{k}», que usa el dashboard")
    elif "frases" in tx:
        errores.append("textos.frases: debe ser un objeto {nombre: texto}")
    textos_con_huecos = [(f"textos.sesiones.{k}", b) for k, ps in (s.items() if isinstance(s, dict) else []) if _pasos(ps) for _, b in ps]
    textos_con_huecos += [(f"textos.frases.{k}", v) for k, v in (fr.items() if isinstance(fr, dict) else []) if isinstance(v, str)]
    for sitio, texto in textos_con_huecos:
        for h in sorted(set(re.findall(r"\{(\w+)\}", texto)) - HUECOS):
            errores.append(f"{sitio}: hueco desconocido «{{{h}}}» (válidos: {', '.join(sorted(HUECOS))})")


def validar(p: dict, tipos: set, usadas_ts: set, usadas_tf: set, origen: str = "ui/plan.js") -> Resultado:
    """Errores y avisos del plan `p`. `tipos`: tipos de día válidos; `usadas_ts` y `usadas_tf`: claves de textos que usa el código."""
    errores, avisos = [], []
    falta = [k for k in ("carreras", "semanas", "detalle", "dias", "textos") if k not in p]
    if falta:
        return Resultado([f"faltan secciones: {', '.join(falta)}"], [], "")
    if not tipos:
        errores.append(f"no se encuentra el mapa COL en {origen}: no se pueden comprobar los tipos de día")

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
        raros = set(s) - set(tipos_sem) - {"calidad", "km_orig", "larga_orig"}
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
    _textos(p["textos"], errores, usadas_ts, usadas_tf, origen)
    sesiones = p["textos"].get("sesiones") if isinstance(p["textos"], dict) else None
    sesiones = len(sesiones) if isinstance(sesiones, dict) else 0
    resumen = (f"{len(p['carreras'])} carreras, {len(semanas)} semanas, {len(p['detalle'])} detalles, "
               f"{len(p['dias'])} días, {sesiones} textos de sesión")
    return Resultado(errores, avisos, resumen)
