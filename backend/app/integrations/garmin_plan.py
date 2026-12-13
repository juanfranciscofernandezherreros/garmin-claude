"""Calendario de Garmin: leerlo y, solo con confirmación, crear, actualizar, mover o renombrar (spec 0100).

No hay borrado ni desprogramación. Lo que Garmin no entrega queda como incompleto: no se reconstruye desde el título.
De las respuestas solo salen los campos de cada sesión.
"""
import time
from datetime import date

from pydantic import TypeAdapter, ValidationError

from app.domain.calculations.comparacion_plan import identidad_garmin
from app.integrations import garmin_entrenamientos as g
from app.schemas.entrenamientos_pdf import MAXIMO_PASOS, PasoSesion

PAUSA = 0.3  # entre llamadas en bucle, como la sincronización
_PASOS = TypeAdapter(list[PasoSesion])
_TIPOS = ("warmup", "cooldown", "interval", "recovery")
_FINES = ("time", "distance", "lap.button")


class _NoConvertible(Exception):
    pass


def meses(desde, hasta):
    """(año, mes) de cada mes que toca el intervalo (fechas date)."""
    anio, mes = desde.year, desde.month
    while (anio, mes) <= (hasta.year, hasta.month):
        yield anio, mes
        anio, mes = (anio + 1, 1) if mes == 12 else (anio, mes + 1)


def entradas(items, desde, hasta):
    """(entradas de entrenamiento del intervalo, cuántas sin fecha legible). Sin repetir las que salen en dos meses."""
    salida, vistas, descartadas = [], set(), 0
    for item in items:
        if not isinstance(item, dict) or item.get("itemType") != "workout":
            continue
        try:
            fecha = date.fromisoformat(str(item.get("date"))[:10])
        except ValueError:
            descartadas += 1
            continue
        if not desde <= fecha <= hasta:
            continue
        clave = item.get("id") or (item.get("workoutId"), fecha, item.get("title"))
        if clave not in vistas:
            vistas.add(clave)
            salida.append({**item, "date": fecha.isoformat()})
    return salida, descartadas


def _paso(paso):
    fin = (paso.get("endCondition") or {}).get("conditionTypeKey")
    tipo = (paso.get("stepType") or {}).get("stepTypeKey")
    if tipo not in _TIPOS or fin not in _FINES:
        raise _NoConvertible
    objetivo = (paso.get("targetType") or {}).get("workoutTargetTypeKey") or "no.target"
    ritmo = None
    if objetivo == "pace.zone":
        velocidades = sorted((paso.get("targetValueOne") or 0, paso.get("targetValueTwo") or 0))
        if velocidades[0] <= 0:
            raise _NoConvertible
        ritmo = {"lento": round(1000 / velocidades[0]), "rapido": round(1000 / velocidades[1])}
    elif objetivo != "no.target":
        raise _NoConvertible  # pulso, potencia…: el plan no lo sabe representar
    valor = None if fin == "lap.button" else paso.get("endConditionValue")
    return {"tipo": tipo, "fin": fin, "valor": valor, "ritmo": ritmo}


def pasos_de(detalle):
    """Los pasos en la forma del plan, o None si no se pueden representar sin inventar nada."""
    try:
        segmentos = detalle["workoutSegments"]
        if len(segmentos) != 1:
            return None
        pasos = []
        for p in segmentos[0]["workoutSteps"]:
            if p.get("type") == "RepeatGroupDTO":
                pasos.append({"tipo": "repeat", "repeticiones": int(p["numberOfIterations"]),
                              "pasos": [_paso(h) for h in p["workoutSteps"]]})
            else:
                pasos.append(_paso(p))
        if not 1 <= len(pasos) <= MAXIMO_PASOS:
            return None
        return _PASOS.dump_python(_PASOS.validate_python(pasos), mode="json")
    except (_NoConvertible, ValidationError, KeyError, TypeError, ValueError, AttributeError):
        return None


def sesion_de(entrada, detalle):
    """La sesión descargada (sin identidad) a partir de su entrada del calendario y, si se pudo leer, su detalle."""
    detalle = detalle if isinstance(detalle, dict) else {}
    deporte = (detalle.get("sportType") or {}).get("sportTypeKey") or entrada.get("sportTypeKey")
    titulo = str(detalle.get("workoutName") or entrada.get("title") or "Entrenamiento de Garmin").strip()[:120]
    pasos = pasos_de(detalle) if detalle else None
    return {"garmin_id": identidad_garmin(entrada.get("workoutId")),
            "programacion_id": identidad_garmin(entrada.get("id")), "fecha": entrada["date"],
            "titulo": titulo or "Entrenamiento de Garmin", "deporte": "carrera" if deporte == "running" else "otro",
            "pasos": pasos, "estado_detalle": "incompleto" if pasos is None else "completo"}


def identidad(garmin_id, fecha, programacion_id, repeticion=0):
    """Estable entre descargas y escrituras: entrenamiento y fecha; si no hay entrenamiento, la entrada."""
    base = f"w:{garmin_id}:{fecha}" if garmin_id else f"s:{programacion_id}" if programacion_id else f"h:{fecha}"
    return f"{base}#{repeticion}" if repeticion else base


def con_identidad(sesiones):
    """Pone a cada sesión su identidad; dos iguales el mismo día no se pisan."""
    vistas, salida = {}, []
    for s in sorted(sesiones, key=lambda s: (s["fecha"], int(s["programacion_id"] or 0))):
        base = identidad(s["garmin_id"], s["fecha"], s["programacion_id"])
        if not s["garmin_id"] and not s["programacion_id"]:
            base = f"{base}:{s['titulo']}"
        vistas[base] = vistas.get(base, -1) + 1
        salida.append({**s, "identidad": f"{base}#{vistas[base]}" if vistas[base] else base})
    return salida


class Garmin(g.Garmin):
    """Las llamadas de la 0100. En las pruebas se sustituye entera. Hereda conectar, subir y programar."""

    pausa = staticmethod(time.sleep)

    def calendario(self, api, anio, mes):
        datos = api.get_scheduled_workouts(anio, mes)
        items = datos.get("calendarItems") if isinstance(datos, dict) else None
        if not isinstance(items, list):
            raise ValueError("calendario no legible")
        return items

    def entrenamiento(self, api, identificador):
        detalle = api.get_workout_by_id(identificador)
        if not isinstance(detalle, dict) or "workoutSegments" not in detalle:
            raise ValueError("entrenamiento no legible")
        return detalle

    def actualizar(self, api, identificador, cuerpo):
        """Rechazado si consta que no se cambió; con cualquier otro error no se sabe."""
        try:
            api.update_workout(identificador, cuerpo)
        except Exception as e:
            if g._rechazo(e):
                raise g.Rechazado from None
            raise

    def mover(self, api, programacion_id, fecha):
        try:
            api.reschedule_workout(programacion_id, str(fecha))
        except Exception as e:
            if g._rechazo(e):
                raise g.Rechazado from None
            raise


def cuerpo_actualizado(detalle, nombre, pasos):
    """El entrenamiento de Garmin con el nombre y los pasos del plan; lo demás se conserva."""
    return {**detalle, **g.cuerpo(nombre, pasos)}
