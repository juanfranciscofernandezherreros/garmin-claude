"""Comparar el plan local con la copia del calendario de Garmin (spec 0100).

Puro: no lee, no escribe ni llama fuera. Cada sesión sale en una sola diferencia; nada se borra y ningún conflicto se
resuelve solo.

local:  {id, fecha, titulo, deporte, pasos|None, garmin_id (texto crudo), estado, cancelada}
garmin: {id, identidad, garmin_id|None, programacion_id|None, fecha, titulo, deporte, pasos|None, presente}
"""
import hashlib
import json

from app.domain.calculations.publicacion import huella

PREFIJO_CANCELADA = "Cancelada · "
_MARCA = PREFIJO_CANCELADA.strip()
DECISIONES = ("conservar_plan", "conservar_garmin", "conservar_ambas", "cancelar")
MOTIVOS = {
    "iguales": "Coinciden.",
    "equivalentes": "Coinciden en fecha y pasos, aunque Garmin no las tiene enlazadas.",
    "sin_detalle": "Coinciden en fecha y nombre; Garmin no entrega los pasos.",
    "solo_local": "Está en el plan y no en Garmin.",
    "solo_garmin": "Está en Garmin y no en el plan.",
    "distintas": "La sesión es la misma, pero no coincide.",
    "cambio_plan": "Ha cambiado en el plan desde la última comparación.",
    "cambio_garmin": "Ha cambiado en Garmin desde la última comparación.",
    "cambio_ambos": "Ha cambiado en los dos lados desde la última comparación.",
    "desaparecida": "Ya no está en el calendario de Garmin.",
    "cancelada_plan": "Está cancelada en el plan y sigue en Garmin.",
    "cancelada_garmin": "Está cancelada en Garmin y sigue en el plan.",
    "cancelada": "Está cancelada.",
    "posible_duplicado": "Puede ser la misma sesión, pero no se puede demostrar.",
    "duplicada_en_plan": "Está repetida en el plan el mismo día.",
    "publicacion_sin_resolver": "Tiene una publicación sin resolver: resuélvela en Entrenamientos.",
}


def identidad_garmin(valor):
    """El identificador real de Garmin, o None. Una fila metida a mano sin Garmin no tiene identidad externa."""
    texto = str(valor) if valor is not None else ""
    return texto if texto.isascii() and texto.isdigit() and int(texto) > 0 else None


def cancelada_en_garmin(titulo):
    return (titulo or "").startswith(_MARCA)


def titulo_limpio(titulo):
    titulo = titulo or ""
    return titulo[len(_MARCA):].strip() if cancelada_en_garmin(titulo) else titulo


def _nombre(titulo):
    return " ".join(titulo_limpio(titulo).casefold().split())


def huella_pasos(sesion):
    if sesion.get("pasos") is None:
        return None
    return huella({"deporte": sesion["deporte"], "pasos": sesion["pasos"]})


def huella_contenido(sesion):
    """Lo que se compara entre lados: fecha, nombre, deporte y pasos."""
    canonico = [sesion["fecha"], _nombre(sesion["titulo"]), sesion["deporte"], huella_pasos(sesion) or ""]
    return hashlib.sha256(json.dumps(canonico, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def estado_local(local):
    return huella_contenido(local) + ("|cancelada" if local["cancelada"] else "")


def estado_garmin(garmin):
    marcas = ("|cancelada" if cancelada_en_garmin(garmin["titulo"]) else "") + ("" if garmin["presente"] else "|ausente")
    return huella_contenido(garmin) + marcas


def activa_local(local):
    return local is not None and not local["cancelada"]


def activa_garmin(garmin):
    return garmin is not None and garmin["presente"] and not cancelada_en_garmin(garmin["titulo"])


def compartidos(garmin):
    """Identificadores de entrenamientos programados en más de una fecha: cambiarlos afectaría a todas."""
    fechas = {}
    for g in garmin:
        if g["presente"] and g["garmin_id"]:
            fechas.setdefault(g["garmin_id"], set()).add(g["fecha"])
    return {i for i, f in fechas.items() if len(f) > 1}


def presentar_sesion(s):
    """La sesión de la copia que se enseña, sin los identificadores de Garmin."""
    return {"id": s["id"], "fecha": s["fecha"], "titulo": s["titulo"], "deporte": s["deporte"], "pasos": s["pasos"],
            "detalle": s["estado_detalle"], "cancelada": cancelada_en_garmin(s["titulo"]),
            "desaparecida": not s["presente"]}


# ------------------------------------------------------------------ operaciones que cabe aplicar
class Bloqueada(Exception):
    """La decisión no se puede aplicar; el mensaje dice por qué."""


def _comprobar(accion, direccion, local, garmin, compartido):
    if direccion == "a_garmin":
        if accion in ("crear", "actualizar") and (local["deporte"] != "carrera" or local["pasos"] is None):
            raise Bloqueada("La sesión del plan no tiene los pasos necesarios para escribirla en Garmin.")
        if accion in ("actualizar", "cancelar"):
            if not garmin["garmin_id"]:
                raise Bloqueada("Garmin no entrega el identificador de esa sesión.")
            if compartido:
                raise Bloqueada("Ese entrenamiento está programado en varias fechas: cámbialo en Garmin Connect.")
        if accion == "actualizar" and local["fecha"] != garmin["fecha"] and not garmin["programacion_id"]:
            raise Bloqueada("No se puede mover de día: cámbialo en Garmin Connect.")
    elif accion in ("crear", "actualizar"):
        if garmin["deporte"] != "carrera" or garmin["pasos"] is None:
            raise Bloqueada("Garmin no entrega los pasos de una carrera: no se reconstruyen.")
        if not garmin["garmin_id"]:
            raise Bloqueada("Garmin no entrega el identificador de esa sesión.")


def operaciones(tipo, motivo, local, garmin, decision, compartido=False):
    """[{accion, direccion}] de una decisión, o Bloqueada. «cancelar» borra del plan; nunca de Garmin."""
    if tipo == "coincidente" or motivo == "publicacion_sin_resolver":
        raise Bloqueada("No hay nada que aplicar.")
    salida = []
    if decision == "conservar_ambas":
        if tipo == "solo_local":
            raise Bloqueada("Solo está en el plan.")
        if local is not None and tipo != "posible_duplicado" or motivo == "duplicada_en_plan":
            return []  # las dos versiones ya están, cada una en su lado
        if not activa_garmin(garmin):
            raise Bloqueada("No está en Garmin.")
        salida.append(("crear", "a_plan"))  # lo de Garmin se guarda en el plan, sin tocar lo que ya hubiera
    elif decision == "cancelar":
        if activa_local(local):
            salida.append(("cancelar", "a_plan"))
    elif decision == "conservar_plan":
        if local is None:
            raise Bloqueada("No está en el plan.")
        if local["cancelada"]:
            raise Bloqueada("No está en el plan.")
        elif garmin is not None and garmin["presente"]:
            salida.append(("actualizar", "a_garmin"))
        else:
            salida.append(("crear", "a_garmin"))
    elif decision == "conservar_garmin":
        if tipo == "solo_local" or motivo == "duplicada_en_plan":
            raise Bloqueada("No está en Garmin.")
        if not activa_garmin(garmin):
            if activa_local(local):
                salida.append(("cancelar", "a_plan"))
        else:
            salida.append(("crear" if local is None else "actualizar", "a_plan"))
    if not salida:
        raise Bloqueada("No hay nada que aplicar.")
    for accion, direccion in salida:
        _comprobar(accion, direccion, local, garmin, compartido)
    return [{"accion": a, "direccion": d} for a, d in salida]


def opciones(tipo, motivo, local, garmin, compartido=False):
    """(opciones aplicables, motivo del bloqueo o None)."""
    validas, bloqueo = [], None
    for decision in DECISIONES:
        try:
            validas.append({"decision": decision,
                            "operaciones": operaciones(tipo, motivo, local, garmin, decision, compartido)})
        except Bloqueada as e:
            if str(e).startswith(("La sesión del plan", "Garmin no entrega", "Ese entrenamiento", "No se puede mover")):
                bloqueo = bloqueo or str(e)
    if motivo == "publicacion_sin_resolver":
        bloqueo = MOTIVOS[motivo]
    return validas, bloqueo


# ------------------------------------------------------------------ clasificación
def par_de(local, garmin):
    """La clave de la pareja. Con las dos partes, por el entrenamiento de Garmin: mover de día no la cambia."""
    partes = [f"l:{local['id']}"] if local else []
    if garmin:
        partes.append(f"g:{(local and garmin['garmin_id']) or garmin['identidad']}")
    return "|".join(partes)


def _diferencia(local, garmin, tipo, motivo, anterior, sugerida):
    huella_l = estado_local(local) if local else None
    huella_g = estado_garmin(garmin) if garmin else None
    base_l, base_g = (anterior or {}).get("base_local"), (anterior or {}).get("base_garmin")
    if tipo == "coincidente":
        base_l, base_g = huella_l, huella_g
    decision = None
    if anterior and (anterior.get("huella_local"), anterior.get("huella_garmin")) == (huella_l, huella_g):
        decision = anterior.get("decision")
    return {"par": par_de(local, garmin), "local_id": local["id"] if local else None,
            "copia_id": garmin["id"] if garmin else None, "tipo": tipo, "motivo": motivo,
            "fecha": (local or garmin)["fecha"], "huella_local": huella_l, "huella_garmin": huella_g,
            "base_local": base_l, "base_garmin": base_g, "decision": decision, "sugerida": sugerida,
            "local": local, "garmin": garmin}


def _enlazada(local, garmin, anterior):
    """(tipo, motivo, sugerida) de una pareja con identidad demostrada."""
    if local["estado"] != "programado":
        return "conflicto", "publicacion_sin_resolver", None
    if not garmin["presente"]:
        return ("coincidente", "cancelada", None) if local["cancelada"] else ("cancelada", "desaparecida", None)
    anulada_g, anulada_l = cancelada_en_garmin(garmin["titulo"]), local["cancelada"]
    if anulada_g and anulada_l:
        return "coincidente", "cancelada", None
    if anulada_l:
        return "cancelada", "cancelada_plan", "conservar_plan"
    if anulada_g:
        return "cancelada", "cancelada_garmin", "conservar_garmin"
    if garmin["pasos"] is None or local["pasos"] is None:
        if (local["fecha"], _nombre(local["titulo"])) == (garmin["fecha"], _nombre(garmin["titulo"])):
            return "coincidente", "sin_detalle", None
    elif huella_contenido(local) == huella_contenido(garmin):
        return "coincidente", "iguales", None
    base_l, base_g = (anterior or {}).get("base_local"), (anterior or {}).get("base_garmin")
    if not base_l or not base_g:
        return "modificada", "distintas", None
    cambio_l, cambio_g = estado_local(local) != base_l, estado_garmin(garmin) != base_g
    if cambio_l and cambio_g:
        return "conflicto", "cambio_ambos", None
    if cambio_l:
        return "modificada", "cambio_plan", "conservar_plan"
    if cambio_g:
        return "modificada", "cambio_garmin", "conservar_garmin"
    return "modificada", "distintas", None


def _enlazar_por_identidad(locales, garmin):
    """{índice local: índice garmin} por identificador de Garmin; la misma fecha manda y una fila presente antes."""
    parejas, usados = {}, set()
    for misma_fecha in (True, False):
        for i, local in enumerate(locales):
            identificador = identidad_garmin(local["garmin_id"])
            if i in parejas or not identificador:
                continue
            candidatos = [j for j, g in enumerate(garmin) if j not in usados and g["garmin_id"] == identificador
                          and (not misma_fecha or g["fecha"] == local["fecha"])]
            if not misma_fecha and len([j for j in candidatos if garmin[j]["presente"]]) > 1:
                continue  # programado en varias fechas y ninguna es la suya: no se elige
            if candidatos:
                j = sorted(candidatos, key=lambda j: (not garmin[j]["presente"], garmin[j]["fecha"]))[0]
                parejas[i] = j
                usados.add(j)
    return parejas


def comparar(locales, garmin, anteriores=None):
    """Las diferencias, ordenadas por fecha. `anteriores`: {par: fila de la comparación anterior}."""
    anteriores = anteriores or {}
    locales = sorted(locales, key=lambda s: (s["fecha"], str(s["id"])))
    garmin = sorted(garmin, key=lambda s: (s["fecha"], s["identidad"]))
    salida, hechos_l, hechos_g = [], set(), set()

    def anadir(i, j, tipo, motivo, sugerida=None):
        local = locales[i] if i is not None else None
        externa = garmin[j] if j is not None else None
        salida.append(_diferencia(local, externa, tipo, motivo, anteriores.get(par_de(local, externa)), sugerida))
        if i is not None:
            hechos_l.add(i)
        if j is not None:
            hechos_g.add(j)

    for i, j in _enlazar_por_identidad(locales, garmin).items():
        anadir(i, j, *_enlazada(locales[i], garmin[j], anteriores.get(par_de(locales[i], garmin[j]))))

    def libres_l():
        return [i for i in range(len(locales)) if i not in hechos_l]

    def libres_g():
        return [j for j in range(len(garmin)) if j not in hechos_g and activa_garmin(garmin[j])]

    for i in libres_l():
        if locales[i]["estado"] != "programado":
            anadir(i, None, "conflicto", "publicacion_sin_resolver")

    # Sin identidad común: solo es equivalente si fecha, deporte y pasos coinciden y no hay más candidatos
    def clave(s):
        marca = huella_pasos(s)
        return (s["fecha"], s["deporte"], marca) if marca else None

    def repetidas(i):
        k = clave(locales[i])
        return bool(k) and any(x != i and not otra["cancelada"] and clave(otra) == k for x, otra in enumerate(locales))

    for i in libres_l():
        k = clave(locales[i])
        if not k or locales[i]["cancelada"] or repetidas(i):
            continue
        iguales = [j for j in libres_g() if clave(garmin[j]) == k]
        if len(iguales) == 1:
            anadir(i, iguales[0], "coincidente", "equivalentes")

    # Posibles duplicados: mismo día y deporte, con nombre o pasos que se parecen o sin pasos para descartarlo
    for i in libres_l():
        local = locales[i]
        if local["cancelada"]:
            continue
        for j in libres_g():
            externa = garmin[j]
            if (local["fecha"], local["deporte"]) != (externa["fecha"], externa["deporte"]):
                continue
            if (_nombre(local["titulo"]) == _nombre(externa["titulo"]) or local["pasos"] is None
                    or externa["pasos"] is None or clave(local) == clave(externa)):
                anadir(i, j, "posible_duplicado", "posible_duplicado")
                break

    for i in libres_l():
        local = locales[i]
        if local["cancelada"]:
            anadir(i, None, "cancelada", "cancelada")
        elif repetidas(i):
            anadir(i, None, "posible_duplicado", "duplicada_en_plan")
        elif identidad_garmin(local["garmin_id"]):
            anadir(i, None, "cancelada", "desaparecida")
        else:
            anadir(i, None, "solo_local", "solo_local")

    for j, externa in enumerate(garmin):
        if j in hechos_g or not externa["presente"]:
            continue  # desaparecida de Garmin y sin pareja en el plan: no queda nada que decidir
        if cancelada_en_garmin(externa["titulo"]):
            anadir(None, j, "cancelada", "cancelada")
        else:
            anadir(None, j, "solo_garmin", "solo_garmin")

    return sorted(salida, key=lambda d: (d["fecha"], d["par"]))
