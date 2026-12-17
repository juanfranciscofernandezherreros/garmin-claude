"""La forma del plan de entrenamiento (spec 0089, T027): montar, resolver y cambiar. Sin base ni red."""
import json

from app.domain.errors import PlanAusente, PlanError, PlanInvalido

# Forma del plan. comprobar.py docs y docs/generar.py la usan para no depender de la red.
SECCIONES = ("carreras", "semanas", "detalle", "dias", "textos")
TEXTOS = ("fuerza_casa", "gimnasio", "carreras", "zara_km", "sesiones", "ritmos", "ritmos_nota", "claves", "frases",
          "objetivo", "bloques", "semana_tipo", "sin_deficit", "articulos")
CAMPOS_SEMANA = ("n", "lunes", "fase", "km", "larga", "clave", "cuestas", "carrera")


def montar(filas):
    """Filas (seccion, clave, datos) → el plan con su forma de siempre."""
    if not filas:  # spec 0106: una cuenta nueva no tiene plan; no es lo mismo que un plan roto
        raise PlanAusente("todavía no hay plan")
    por = {}
    for seccion, clave, datos in filas:
        por.setdefault(seccion, {})[clave] = datos
    falta = [s for s in SECCIONES if s not in por]
    if falta:
        raise PlanError(f"al plan de la base le falta: {', '.join(falta)}")
    plan = {"_info": por["_info"][""]} if "_info" in por else {}
    plan["carreras"] = sorted(por["carreras"].values(), key=lambda r: (r.get("fecha", ""), r.get("nombre", "")))
    plan["semanas"] = sorted(por["semanas"].values(), key=lambda w: w.get("n", 0))
    plan["detalle"] = {k: por["detalle"][k] for k in sorted(por["detalle"], key=lambda k: (len(k), k))}
    plan["dias"] = {k: por["dias"][k] for k in sorted(por["dias"])}
    plan["textos"] = dict(por["textos"])
    return plan


def huecos_objetivo(objetivo):
    """Los huecos del objetivo (spec 0063): se pueden escribir en cualquier texto del plan."""
    h, m = (int(x) for x in objetivo["media"].split(":"))
    ritmo = round((h * 3600 + m * 60) / 21.0975)
    meta = float(objetivo["peso_kg"])
    return {"{objetivo_media}": objetivo["media"], "{ritmo_media}": f"{ritmo // 60}:{ritmo % 60:02d}",
            "{peso_meta}": f"{meta:g}".replace(".", ","), "{peso_limite}": str(-int(-meta // 1))}


def resolver(plan):
    """El plan con los huecos del objetivo ya rellenados: lo que ven el dashboard, el entrenador y las apps."""
    huecos = huecos_objetivo(plan["textos"]["objetivo"])

    def rellenar(v):
        if isinstance(v, str):
            for k, x in huecos.items():
                v = v.replace(k, x)
            return v
        if isinstance(v, list):
            return [rellenar(x) for x in v]
        if isinstance(v, dict):
            return {k: rellenar(x) for k, x in v.items()}
        return v

    return rellenar(plan)


def clave_de(seccion, datos):
    """La clave que corresponde a los datos, en las secciones que la llevan dentro."""
    if not isinstance(datos, dict):
        return None
    if seccion == "semanas":
        return str(datos.get("n"))
    if seccion == "carreras":
        return f"{datos.get('fecha')} {datos.get('nombre')}"
    return None


def aplicar(plan, seccion, clave, datos=None, borrar=False):
    """Devuelve una copia del plan con el cambio aplicado (sin escribir nada)."""
    if seccion not in SECCIONES:
        raise PlanInvalido(f"sección desconocida «{seccion}» (válidas: {', '.join(SECCIONES)})")
    nuevo = json.loads(json.dumps(plan))
    if seccion in ("semanas", "carreras"):
        lista = nuevo[seccion]
        indice = next((i for i, x in enumerate(lista) if clave_de(seccion, x) == clave), None)
        if borrar:
            if indice is None:
                raise PlanInvalido(f"no existe {seccion}.{clave}")
            del lista[indice]
            return nuevo
        if clave_de(seccion, datos) != clave:
            raise PlanInvalido(f"la clave «{clave}» no coincide con los datos («{clave_de(seccion, datos)}»)")
        if indice is None:
            lista.append(datos)
        else:
            lista[indice] = datos
        orden = (lambda w: w.get("n", 0)) if seccion == "semanas" else (lambda r: (r.get("fecha", ""), r.get("nombre", "")))
        lista.sort(key=orden)
    elif borrar:
        if clave not in nuevo[seccion]:
            raise PlanInvalido(f"no existe {seccion}.{clave}")
        del nuevo[seccion][clave]
    else:
        nuevo[seccion][clave] = datos
    return nuevo
