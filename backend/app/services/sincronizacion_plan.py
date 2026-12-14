"""Preparar, confirmar, resolver y reintentar la sincronización del plan con Garmin (spec 0100).

Preparar no llama a Garmin. Nada se escribe sin confirmación y sin haber visto cuántas escrituras son. Cada llamada va
detrás de su estado guardado: si no se sabe cómo acabó, queda «incierta» y no se reenvía. «Cancelar» borra
la sesión del plan y de la base; en Garmin no se borra ni se desprograma nada.
"""
import logging
from datetime import date

from app.domain.calculations import comparacion_plan as cp
from app.domain.errors import Conflicto, ErrorSincronizacion, NoExiste, ReglaIncumplida
from app.integrations import garmin_entrenamientos as g
from app.integrations import garmin_plan as gp
from app.services.comparacion_plan_garmin import CAMBIADA, Comparador, vigente

log = logging.getLogger(__name__)

SIN_SESION = "No se ha podido abrir la sesión de Garmin. No se ha escrito nada."
SIN_LECTURA = "No se ha podido leer Garmin antes de escribir. No se ha escrito nada."
RECHAZADA = "Garmin ha rechazado el cambio. No se ha escrito nada."
INCIERTA = "No se sabe si Garmin lo ha aplicado. Compruébalo antes de repetir; no se reenviará solo."
HECHO = "Aplicado en Garmin."
HECHO_PLAN = "Aplicado en el plan."
SIN_COPIA = "Aplicado en Garmin, pero no se ha podido actualizar este ordenador: vuelve a descargar."


def presentar(op):
    return {"id": op["id"], "diferenciaId": op["diferencia_id"], "accion": op["accion"], "direccion": op["direccion"],
            "estado": op["estado"], "fecha": op["fecha"], "titulo": op["titulo"], "resultado": op["resultado"],
            "creadaEn": op["creada_en"], "confirmadaEn": op["confirmada_en"], "actualizadaEn": op["actualizado"]}


def _igual_en_garmin(detalle, titulo, pasos):
    """El entrenamiento leído tiene ese nombre y esos pasos."""
    leidos = gp.pasos_de(detalle)
    if (detalle.get("workoutName") or "").strip()[:120] != titulo:
        return False
    if leidos is None or pasos is None:
        return leidos is None and pasos is None
    return cp.huella_pasos({"deporte": "carrera", "pasos": leidos}) == cp.huella_pasos({"deporte": "carrera",
                                                                                       "pasos": pasos})


class SincronizadorPlan:
    def __init__(self, plan, registro, garmin=None):
        """plan: repositories.plan_garmin; registro: repositories.sincronizacion_plan."""
        self.plan, self.registro, self.garmin = plan, registro, garmin or gp.Garmin()
        self.comparador = Comparador(plan, registro)

    def _recomparar(self):
        """Tras escribir, la comparación guardada vuelve a decir cómo está cada lado. No llama a Garmin."""
        try:
            ultima = self.registro.ultima_comparacion()
            if ultima:
                self.comparador.comparar(ultima["desde"], ultima["hasta"])
        except Exception as e:  # noqa: BLE001 — lo aplicado ya está guardado
            log.warning("No se ha podido repetir la comparación (%s)", type(e).__name__)

    # ------------------------------------------------------------------ consultas
    def estado(self):
        self.registro.cerrar_abandonadas()
        return {"descarga": self.plan.ultima_descarga(), "comparacion": self.registro.ultima_comparacion(),
                **self.registro.recuentos()}

    def historial(self):
        self.registro.cerrar_abandonadas()
        return {"operaciones": [presentar(o) for o in self.registro.operaciones()]}

    # ------------------------------------------------------------------ preparar
    def _lados(self, diferencia):
        local = self.plan.local(diferencia["local_id"]) if diferencia["local_id"] else None
        garmin = self.plan.copia_por_id(diferencia["copia_id"]) if diferencia["copia_id"] else None
        return local, garmin

    def preparar(self, selecciones):
        """selecciones: [(id de la diferencia, decisión)]. Solo escribe en la base local."""
        self.registro.cerrar_abandonadas()
        if len({i for i, _ in selecciones}) != len(selecciones):
            raise ReglaIncumplida("Cada diferencia va una sola vez.")
        preparadas, bloqueos = [], []
        for identificador, decision in selecciones:
            dif = self.registro.diferencia(identificador)
            if not dif:
                raise NoExiste("Esa diferencia ya no existe: vuelve a comparar.")
            local, garmin = self._lados(dif)
            if not vigente(dif, local, garmin):
                bloqueos.append({"diferenciaId": identificador, "motivo": CAMBIADA})
                continue
            compartido = bool(garmin and garmin["garmin_id"]
                              in cp.compartidos(self.plan.copia(dif["desde"], dif["hasta"])))
            try:
                previstas = cp.operaciones(dif["tipo"], dif["motivo"], local, garmin, decision, compartido)
            except cp.Bloqueada as e:
                bloqueos.append({"diferenciaId": identificador, "motivo": str(e)})
                continue
            if self.registro.hay_abierta(dif["par"], dif["local_id"], dif["copia_id"]):
                bloqueos.append({"diferenciaId": identificador,
                                 "motivo": "Hay una operación sin resolver sobre esta sesión."})
                continue
            self.registro.decidir(identificador, decision)
            self.registro.descartar_pendientes(dif["par"])
            for p in previstas:
                # Crear en el plan se puede repetir: la sesión se puede haber borrado; `crear_local` evita duplicados
                creacion_local = (p["accion"], p["direccion"]) == ("crear", "a_plan")
                if not creacion_local and self.registro.ya_aplicada(
                        dif["par"], p["accion"], p["direccion"], dif["huella_local"], dif["huella_garmin"]):
                    bloqueos.append({"diferenciaId": identificador, "motivo": "Ya está aplicada."})
                    continue
                # Se enseña lo que se va a escribir: al cancelar, el lado que cambia; si no, el de origen
                al_plan = p["direccion"] == "a_plan"
                origen = (local if al_plan else garmin) if p["accion"] == "cancelar" else (garmin if al_plan else local)
                preparadas.append(self.registro.crear_operacion({
                    "diferencia_id": identificador, "par": dif["par"], "accion": p["accion"],
                    "direccion": p["direccion"], "fecha": origen["fecha"], "titulo": origen["titulo"],
                    "local_id": dif["local_id"], "copia_id": dif["copia_id"], "huella_local": dif["huella_local"],
                    "huella_garmin": dif["huella_garmin"]}))
        return {"operaciones": [presentar(o) for o in preparadas],
                "escriturasGarmin": sum(o["direccion"] == "a_garmin" for o in preparadas), "bloqueos": bloqueos}

    # ------------------------------------------------------------------ confirmar
    def confirmar(self, identificadores, escrituras_garmin, confirmada):
        if confirmada is not True:
            raise ReglaIncumplida("Falta la confirmación: no se ha escrito nada.")
        self.registro.cerrar_abandonadas()
        operaciones = []
        for i in dict.fromkeys(identificadores):
            op = self.registro.operacion(i)
            if not op:
                raise NoExiste("Esa operación no existe.")
            if op["estado"] != "pendiente":
                raise Conflicto("Alguna operación ya no está pendiente. No se ha escrito nada.")
            operaciones.append(op)
        if sum(o["direccion"] == "a_garmin" for o in operaciones) != escrituras_garmin:
            raise ReglaIncumplida("El número de escrituras en Garmin no es el confirmado. No se ha escrito nada.")
        sesion = {}
        operaciones.sort(key=lambda o: o["direccion"] != "a_garmin")
        for op in operaciones:
            self._ejecutar(op, sesion)
        self._recomparar()
        return {"operaciones": [presentar(self.registro.operacion(o["id"])) for o in operaciones]}

    def _sigue_igual(self, op, local, garmin):
        """Cancelar mira solo el lado que escribe; crear y actualizar, los dos."""
        hl = cp.estado_local(local) if local else None
        hg = cp.estado_garmin(garmin) if garmin else None
        if op["accion"] == "cancelar":
            return hl == op["huella_local"] if op["direccion"] == "a_plan" else hg == op["huella_garmin"]
        return (hl, hg) == (op["huella_local"], op["huella_garmin"])

    def _ejecutar(self, op, sesion):
        intento = op["intento"]
        if not self.registro.transicion(op["id"], "pendiente", intento, "confirmada", confirmar=True):
            return
        local, garmin = self._lados(op)
        if not self._sigue_igual(op, local, garmin):
            self.registro.transicion(op["id"], "confirmada", intento, "rechazada", resultado=CAMBIADA)
            return
        if not self.registro.transicion(op["id"], "confirmada", intento, "en_curso", sumar_intento=True):
            return
        op["intento"] = intento + 1
        if op["direccion"] == "a_plan":
            estado, mensaje = self._al_plan(op, local, garmin)
        else:
            estado, mensaje = self._a_garmin(op, local, garmin, sesion)
        self.registro.transicion(op["id"], "en_curso", op["intento"], estado, resultado=mensaje)

    def _al_plan(self, op, local, garmin):
        """Solo la base local."""
        try:
            if op["accion"] == "cancelar":
                hecho = self.plan.borrar_local(local["id"])
            else:
                contenido = {"nombre": cp.titulo_limpio(garmin["titulo"]), "deporte": "carrera",
                             "pasos": garmin["pasos"]}
                if op["accion"] == "crear":
                    hecho = self.plan.crear_local(garmin["fecha"], contenido, garmin["garmin_id"])
                else:
                    hecho = self.plan.actualizar_local(local["id"], garmin["fecha"], contenido, garmin["garmin_id"])
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("No se ha podido escribir en el plan (%s)", type(e).__name__)
            return "error", "No se ha podido guardar en este ordenador."
        if not hecho:
            return "rechazada", "No se ha cambiado: ya hay una sesión igual ese día o la sesión ya no está."
        return "aplicada", HECHO_PLAN

    def _abrir(self, sesion):
        if "api" not in sesion:
            sesion["api"] = self.garmin.conectar()
        return sesion["api"]

    def _a_garmin(self, op, local, garmin, sesion):
        try:
            api = self._abrir(sesion)
        except g.SinSesion:
            return "error", SIN_SESION
        if op["accion"] == "crear":
            return self._crear(api, op, local)
        return self._cambiar(api, op, local, garmin)

    def _escribir(self, llamada, rechazo=RECHAZADA):
        """None si ha ido bien; (estado, mensaje) si no."""
        try:
            llamada()
        except g.Rechazado:
            return "rechazada", rechazo
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("Escritura en Garmin sin resultado conocido (%s)", type(e).__name__)
            return "incierta", INCIERTA
        return None

    def _en_calendario(self, api, fecha):
        dia = date.fromisoformat(fecha)
        entradas, _ = gp.entradas(self.garmin.calendario(api, dia.year, dia.month), dia, dia)
        return entradas

    def _crear(self, api, op, local):
        identificador = op["garmin_id"]
        if not identificador:
            try:
                entradas = self._en_calendario(api, local["fecha"])
            except Exception as e:  # noqa: BLE001
                log.warning("No se ha podido leer Garmin antes de crear (%s)", type(e).__name__)
                return "error", SIN_LECTURA
            if any((e.get("title") or "").strip() == local["titulo"] for e in entradas):
                return "rechazada", "Garmin ya tiene una sesión con ese nombre ese día: descarga y compara otra vez."
            try:
                identificador = self.garmin.subir(api, local["titulo"], local["pasos"])
            except g.Rechazado:
                return "rechazada", RECHAZADA
            except Exception as e:  # noqa: BLE001
                log.warning("Subida a Garmin sin resultado conocido (%s)", type(e).__name__)
                return "incierta", INCIERTA
            if not identificador:
                return "incierta", INCIERTA
            identificador = str(identificador)
            try:  # antes de programar: un corte no pierde el identificador
                guardado = self.registro.transicion(op["id"], "en_curso", op["intento"], "en_curso",
                                                    garmin_id=identificador)
            except Exception as e:  # noqa: BLE001
                log.warning("No se ha podido guardar la creación (%s)", type(e).__name__)
                guardado = False
            if not guardado:
                return "incierta", "Creada en Garmin sin programar y sin guardar aquí: compruébalo en Garmin Connect."
        fallo = self._escribir(lambda: self.garmin.programar(api, identificador, local["fecha"]),
                               "Creada en Garmin, sin programar. Al reintentar solo se programa.")
        if fallo:
            return fallo
        return self._anotar_creada(local, identificador)

    def _anotar_creada(self, local, identificador):
        try:
            self.plan.enlazar_local(local["id"], identificador)
            self.plan.poner_copia({
                "identidad": gp.identidad(identificador, local["fecha"], None), "garmin_id": identificador,
                "programacion_id": None, "fecha": local["fecha"], "titulo": local["titulo"], "deporte": "carrera",
                "pasos": local["pasos"], "estado_detalle": "completo"})
        except Exception as e:  # noqa: BLE001
            log.warning("No se ha podido actualizar la copia (%s)", type(e).__name__)
            return "aplicada", SIN_COPIA
        return "aplicada", HECHO

    def _objetivo(self, op, local, garmin):
        """(nombre, pasos, fecha) que deben quedar en Garmin."""
        if op["accion"] == "cancelar":
            return (cp.PREFIJO_CANCELADA + cp.titulo_limpio(garmin["titulo"]))[:120], garmin["pasos"], garmin["fecha"]
        return local["titulo"], local["pasos"], local["fecha"]

    def _cambiar(self, api, op, local, garmin):
        """Actualizar o marcar como cancelada: reemplaza el entrenamiento, sin borrarlo."""
        try:
            detalle = self.garmin.entrenamiento(api, garmin["garmin_id"])
        except Exception as e:  # noqa: BLE001
            log.warning("No se ha podido leer Garmin antes de cambiar (%s)", type(e).__name__)
            return "error", SIN_LECTURA
        nombre, pasos, fecha = self._objetivo(op, local, garmin)
        ya = _igual_en_garmin(detalle, nombre, pasos)
        if not ya and not _igual_en_garmin(detalle, garmin["titulo"], garmin["pasos"]):
            return "rechazada", "La sesión ha cambiado en Garmin: descarga y compara otra vez."
        if op["accion"] == "cancelar":
            if not ya:
                fallo = self._escribir(lambda: self.garmin.actualizar(
                    api, garmin["garmin_id"], {**detalle, "workoutName": nombre}))
                if fallo:
                    return fallo
        else:
            if not ya:
                fallo = self._escribir(lambda: self.garmin.actualizar(
                    api, garmin["garmin_id"], gp.cuerpo_actualizado(detalle, nombre, pasos)))
                if fallo:
                    return fallo
            if fecha != garmin["fecha"]:
                fallo = self._escribir(lambda: self.garmin.mover(api, garmin["programacion_id"], fecha),
                                       "Contenido actualizado en Garmin, pero no se ha podido mover de día.")
                if fallo:
                    return fallo
        try:
            if local and op["accion"] == "actualizar":
                self.plan.enlazar_local(local["id"], garmin["garmin_id"])
            self.plan.cambiar_copia(garmin["id"], gp.identidad(garmin["garmin_id"], fecha, None), fecha, nombre, pasos)
        except Exception as e:  # noqa: BLE001
            log.warning("No se ha podido actualizar la copia (%s)", type(e).__name__)
            return "aplicada", SIN_COPIA
        return "aplicada", HECHO

    # ------------------------------------------------------------------ resolver y reintentar
    def _operacion(self, identificador, estado, mensaje):
        self.registro.cerrar_abandonadas()
        op = self.registro.operacion(identificador)
        if not op:
            raise NoExiste("Esa operación no existe.")
        if op["estado"] != estado:
            raise Conflicto(mensaje)
        return op

    def resolver(self, identificador, modo, resultado=None):
        """Consultar solo lee Garmin. Ni consultar ni apuntar a mano reenvían nada."""
        op = self._operacion(identificador, "incierta", "Esa operación no está pendiente de comprobar.")
        if modo == "manual":
            estado, mensaje = (("resuelta", "Comprobado a mano: está aplicada.") if resultado == "aplicada" else
                               ("rechazada", "Comprobado a mano: no está aplicada. Puedes reintentar."))
        else:
            estado, mensaje = self._consultar(op)
        if not self.registro.transicion(op["id"], "incierta", op["intento"], estado, resultado=mensaje):
            raise Conflicto("La operación ha cambiado mientras tanto.")
        self._recomparar()
        return presentar(self.registro.operacion(op["id"]))

    def _consultar(self, op):
        local, garmin = self._lados(op)
        try:
            api = self.garmin.conectar()
            if op["accion"] == "crear":
                entradas = self._en_calendario(api, op["fecha"])
                esta = next((e for e in entradas if
                             (str(e.get("workoutId")) == op["garmin_id"] if op["garmin_id"]
                              else (e.get("title") or "").strip() == op["titulo"])), None)
                if esta is None or local is None:
                    return "incierta", ("No aparece en el calendario de Garmin. Si compruebas que no está, márcala "
                                        "como no aplicada.")
                self._anotar_creada(local, str(esta.get("workoutId")))
                return "aplicada", "Comprobado en Garmin: está programada."
            if garmin is None:
                return "incierta", "No se puede comprobar aquí: míralo en Garmin Connect y apúntalo a mano."
            detalle = self.garmin.entrenamiento(api, garmin["garmin_id"])
            nombre, pasos, fecha = self._objetivo(op, local, garmin)
            movida = fecha == garmin["fecha"] or any(
                str(e.get("workoutId")) == garmin["garmin_id"] for e in self._en_calendario(api, fecha))
        except Exception as e:  # noqa: BLE001 — incluye no poder abrir la sesión
            log.warning("No se ha podido comprobar en Garmin (%s)", type(e).__name__)
            raise ErrorSincronizacion("No se ha podido consultar Garmin. La operación sigue sin resolver.") from None
        if movida and _igual_en_garmin(detalle, nombre, pasos):
            try:
                self.plan.cambiar_copia(garmin["id"], gp.identidad(garmin["garmin_id"], fecha, None), fecha, nombre,
                                        pasos)
            except Exception as e:  # noqa: BLE001
                log.warning("No se ha podido actualizar la copia (%s)", type(e).__name__)
            return "aplicada", "Comprobado en Garmin: está aplicada."
        if _igual_en_garmin(detalle, garmin["titulo"], garmin["pasos"]):
            return "rechazada", "Comprobado en Garmin: no se llegó a aplicar. Puedes reintentar."
        return "incierta", "Garmin tiene otra cosa distinta: revísalo en Garmin Connect y apúntalo a mano."

    def reintentar(self, identificador):
        """Solo lo que consta rechazado vuelve a «pendiente»; hay que confirmarlo otra vez."""
        op = self._operacion(identificador, "rechazada", "Solo se puede reintentar lo que consta rechazado.")
        if self.registro.hay_abierta(op["par"], op["local_id"], op["copia_id"]):
            raise Conflicto("Hay una operación sin resolver sobre esta sesión.")
        if not self.registro.transicion(op["id"], "rechazada", op["intento"], "pendiente"):
            raise Conflicto("La operación ha cambiado mientras tanto.")
        return presentar(self.registro.operacion(op["id"]))
