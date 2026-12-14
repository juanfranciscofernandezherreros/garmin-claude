"""Dobles de la spec 0100: los dos repositorios en memoria (un solo usuario) y Garmin. Sin red ni base."""
import uuid
from unittest import mock

from app.integrations import garmin_entrenamientos as g
from app.integrations import garmin_plan as gp


class ClientePlanFalso:
    """El cliente de garminconnect: calendario y entrenamientos inventados. `fallos`: {método: excepción}."""

    def __init__(self, calendario=(), entrenamientos=None, **fallos):
        self.calendario, self.entrenamientos, self.fallos = list(calendario), dict(entrenamientos or {}), fallos
        self.escrituras = []

    def _fallo(self, metodo):
        if metodo in self.fallos:
            raise self.fallos[metodo]

    def get_scheduled_workouts(self, anio, mes):
        self._fallo("get_scheduled_workouts")
        prefijo = f"{anio:04d}-{mes:02d}"
        return {"calendarItems": [e for e in self.calendario if str(e["date"]).startswith(prefijo)]}

    def get_workout_by_id(self, identificador):
        self._fallo("get_workout_by_id")
        return self.entrenamientos[str(identificador)]

    def upload_workout(self, cuerpo):
        self._fallo("upload_workout")
        self.escrituras.append(("subir", cuerpo["workoutName"]))
        return {"workoutId": 900}

    def schedule_workout(self, identificador, fecha):
        self._fallo("schedule_workout")
        self.escrituras.append(("programar", str(identificador), fecha))
        return {}

    def update_workout(self, identificador, cuerpo):
        self._fallo("update_workout")
        self.escrituras.append(("actualizar", str(identificador), cuerpo["workoutName"]))
        self.entrenamientos[str(identificador)] = cuerpo

    def reschedule_workout(self, programacion_id, fecha):
        self._fallo("reschedule_workout")
        self.escrituras.append(("mover", str(programacion_id), fecha))


class GarminPlanFalso(gp.Garmin):
    """El adaptador real con el cliente simulado y sin pausas."""

    pausa = staticmethod(lambda segundos: None)

    def __init__(self, sin_sesion=False, **cliente):
        self.cliente, self.sin_sesion, self.conexiones = ClientePlanFalso(**cliente), sin_sesion, 0

    def conectar(self):
        self.conexiones += 1
        if self.sin_sesion:
            raise g.SinSesion
        return self.cliente


class RepoPlanMemoria:
    """El contrato de app/repositories/plan_garmin."""

    def __init__(self, locales=(), copia=()):
        self.sesiones = {s["id"]: dict(s) for s in locales}
        self.remotas = {s["id"]: dict(s) for s in copia}
        self.descargas = {}

    # ---- copia y descargas
    def guardar_descarga(self, desde, hasta, sesiones):
        vistas = set()
        for s in sesiones:
            self.poner_copia(s)
            vistas.add(s["identidad"])
        for s in self.remotas.values():
            if desde <= s["fecha"] <= hasta and s["identidad"] not in vistas:
                s["presente"] = False
        descarga = {"desde": desde, "hasta": hasta, "consultadaEn": "2099-03-01T10:00:00Z", "sesiones": len(sesiones),
                    "incompletas": sum(s["estado_detalle"] == "incompleto" for s in sesiones), "actualizada": True,
                    "ultimoIntento": "2099-03-01T10:00:00Z"}
        self.descargas[(desde, hasta)] = descarga
        return descarga

    def anotar_fallo(self, desde, hasta):
        previa = self.descargas.get((desde, hasta), {"desde": desde, "hasta": hasta, "consultadaEn": None,
                                                     "sesiones": 0, "incompletas": 0})
        self.descargas[(desde, hasta)] = {**previa, "actualizada": False, "ultimoIntento": "2099-03-02T10:00:00Z"}

    def ultima_descarga(self):
        return next(reversed(self.descargas.values()), None)

    def cubre(self, desde, hasta):
        return next((d for d in self.descargas.values()
                     if d["consultadaEn"] and d["desde"] <= desde and d["hasta"] >= hasta), None)

    def copia(self, desde=None, hasta=None):
        return [dict(s) for s in self.remotas.values()
                if (desde or s["fecha"]) <= s["fecha"] <= (hasta or s["fecha"])]

    def copia_por_id(self, identificador):
        s = self.remotas.get(identificador)
        return dict(s) if s else None

    def poner_copia(self, sesion):
        previa = next((s for s in self.remotas.values() if s["identidad"] == sesion["identidad"]), None)
        identificador = previa["id"] if previa else str(uuid.uuid4())
        self.remotas[identificador] = {**sesion, "id": identificador, "presente": True}

    def cambiar_copia(self, identificador, identidad, fecha, titulo, pasos):
        self.remotas[identificador].update(identidad=identidad, fecha=fecha, titulo=titulo, pasos=pasos)

    # ---- sesiones del plan
    def locales(self, desde, hasta):
        return [dict(s) for s in self.sesiones.values() if desde <= s["fecha"] <= hasta]

    def local(self, identificador):
        s = self.sesiones.get(identificador)
        return dict(s) if s else None

    def crear_local(self, fecha, contenido, garmin_id):
        if any(s["garmin_id"] == garmin_id and s["fecha"] == fecha for s in self.sesiones.values()):
            return False
        identificador = str(uuid.uuid4())
        self.sesiones[identificador] = {"id": identificador, "fecha": fecha, "titulo": contenido["nombre"],
                                        "deporte": "carrera", "pasos": contenido["pasos"], "garmin_id": garmin_id,
                                        "estado": "programado", "cancelada": False}
        return True

    def actualizar_local(self, identificador, fecha, contenido, garmin_id):
        self.sesiones[identificador].update(fecha=fecha, titulo=contenido["nombre"], pasos=contenido["pasos"],
                                            garmin_id=garmin_id, cancelada=False)
        return True

    def enlazar_local(self, identificador, garmin_id):
        self.sesiones[identificador]["garmin_id"] = garmin_id
        return True

    def cancelar_local(self, identificador):
        self.sesiones[identificador]["cancelada"] = True
        return True


class RegistroMemoria:
    """El contrato de app/repositories/sincronizacion_plan."""

    def __init__(self):
        self.filas, self.vigentes, self.ops, self.comparacion = {}, [], {}, None

    def anteriores(self):
        return {f["par"]: dict(f) for f in self.filas.values()}

    def guardar_diferencias(self, desde, hasta, diferencias):
        self.vigentes = []
        for d in diferencias:
            previa = next((f for f in self.filas.values() if f["par"] == d["par"]), None)
            identificador = previa["id"] if previa else str(uuid.uuid4())
            fila = {k: v for k, v in d.items() if k not in ("local", "garmin")}
            fila.update(id=identificador, desde=desde, hasta=hasta, comparada_en="2099-03-01T10:05:00Z")
            self.filas[identificador] = fila
            self.vigentes.append(identificador)
        self.comparacion = {"desde": desde, "hasta": hasta, "comparadaEn": "2099-03-01T10:05:00Z"}
        return self.diferencias()

    def diferencias(self):
        return [dict(self.filas[i]) for i in self.vigentes]

    def diferencia(self, identificador):
        return dict(self.filas[identificador]) if identificador in self.vigentes else None

    def decidir(self, identificador, decision):
        self.filas[identificador]["decision"] = decision

    def hay_abierta(self, par, local_id=None, copia_id=None):
        return any(o["estado"] in ("confirmada", "en_curso", "incierta")
                   and (o["par"] == par or (local_id and o["local_id"] == local_id)
                        or (copia_id and o["copia_id"] == copia_id)) for o in self.ops.values())

    def ya_aplicada(self, par, accion, direccion, huella_local, huella_garmin):
        return any((o["par"], o["accion"], o["direccion"], o["huella_local"], o["huella_garmin"])
                   == (par, accion, direccion, huella_local, huella_garmin)
                   and o["estado"] in ("aplicada", "resuelta") for o in self.ops.values())

    def descartar_pendientes(self, par):
        for i in [i for i, o in self.ops.items() if o["par"] == par and o["estado"] == "pendiente"
                  and not o["confirmada_en"]]:
            del self.ops[i]

    def crear_operacion(self, op):
        identificador = str(uuid.uuid4())
        self.ops[identificador] = {
            **op, "id": identificador, "estado": "pendiente", "intento": 0, "garmin_id": None, "resultado": None,
            "creada_en": "2099-03-01T10:10:00Z", "confirmada_en": None, "actualizado": "2099-03-01T10:10:00Z"}
        return dict(self.ops[identificador])

    def operacion(self, identificador):
        o = self.ops.get(identificador)
        return dict(o) if o else None

    def operaciones(self):
        return [dict(o) for o in self.ops.values()]

    def transicion(self, identificador, desde, intento, estado, resultado=None, garmin_id=None, confirmar=False,
                   sumar_intento=False):
        o = self.ops[identificador]
        if o["estado"] != desde or o["intento"] != intento:
            return False
        o.update(estado=estado, resultado=resultado, intento=intento + (1 if sumar_intento else 0),
                 garmin_id=garmin_id or o["garmin_id"])
        if confirmar:
            o["confirmada_en"] = "2099-03-01T10:11:00Z"
        return True

    def cerrar_abandonadas(self):
        pass

    def recuentos(self):
        estados = [o["estado"] for o in self.ops.values()]
        return {"pendientes": sum(e in ("pendiente", "confirmada", "en_curso", "rechazada") for e in estados),
                "conflictos": sum(self.filas[i]["tipo"] in ("conflicto", "posible_duplicado")
                                  and self.filas[i]["decision"] != "conservar_ambas" for i in self.vigentes),
                "inciertas": estados.count("incierta")}

    def ultima_comparacion(self):
        return self.comparacion


def sin_red(prueba):
    """Cualquier conexión de verdad hace fallar la prueba."""
    for objetivo in ("socket.socket.connect", "socket.create_connection"):
        red = mock.patch(objetivo, side_effect=AssertionError("llamada de red en una prueba"))
        red.start()
        prueba.addCleanup(red.stop)
