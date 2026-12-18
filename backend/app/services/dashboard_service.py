"""Caso de uso del dashboard (spec 0089, T016): lee, calcula y compone la respuesta. Sin presentación.

Equivale a datos_dashboard.construir(). Las dependencias se pueden sustituir para probar sin base.
"""
import logging
from datetime import datetime

from app.domain.calculations import datos_garmin as dg
from app.domain.calculations.dias_garmin import con_sesiones
from app.domain.calculations.resumen import coach
from app.domain.errors import ErrorDashboard, ErrorLectura, PlanAusente
from app.domain.identidad import identidad_peticion
from app.repositories import garmin_data, training_plan
from app.schemas.dashboard import DashboardResponse, SincronizacionResumen

VERSION = "1"
CAPACIDADES = {"notas": True, "comidas": True, "sincronizar": True, "publicar_garmin": True, "interpretar_pdf": True}
# Spec 0106: una cuenta ordinaria no usa las integraciones del propietario. No es un permiso (lo decide el servidor
# en cada ruta), solo lo que la web enseña.
CAPACIDADES_USUARIO = {"notas": True, "comidas": True, "sincronizar": False, "publicar_garmin": False,
                       "interpretar_pdf": False}


class Incompleto(ErrorDashboard):
    """Sin actividades o sin plan (spec 0106): no se calcula nada; la respuesta lo dice con sus estados."""

    def __init__(self, estado_datos, estado_plan):
        super().__init__("No hay actividades o plan con los que calcular el panel.")
        self.estado_datos, self.estado_plan = estado_datos, estado_plan


def capacidades():
    identidad = identidad_peticion()
    return dict(CAPACIDADES_USUARIO if identidad is not None and not identidad.propietario else CAPACIDADES)
log = logging.getLogger("garmin.api")


def _entrenador(filas, detalle, pl, lthr):
    return coach(filas, detalle, pl, lthr=lthr)


def construir(datos=garmin_data, plan=training_plan, entrenador=_entrenador):
    """(D, X, PL) como los de api/datos. Lanza ErrorDashboard con un mensaje que se puede enseñar."""
    try:
        bd = datos.leer_todo()
    except ErrorLectura as e:
        raise ErrorDashboard(f"No se puede generar el dashboard: {e}.") from None
    try:
        leido = plan.leer()
    except PlanAusente:
        raise Incompleto("parcial" if bd["actividades"] else "sin_datos", "ausente") from None
    except ErrorLectura as e:
        raise ErrorDashboard(f"No se puede leer el plan: {e}.") from None
    if not bd["actividades"]:
        raise Incompleto("sin_datos", "publicado")
    if not plan.es_valido(leido):
        raise ErrorDashboard("El plan tiene errores de formato. Corrígelos con backend\\app\\cli\\plan.py y vuelve a intentarlo.")
    try:
        dg.comprobar_textos(leido)
        interno = dg.plan_interno(plan.resolver(leido))
    except dg.PlanInvalido as e:
        raise ErrorDashboard(str(e)) from None
    filas, detalle, pl = dg.componer(bd, interno)
    leer = getattr(plan, "leer_sesiones", None)
    try:  # los días con sesiones de Garmin, antes de calcular nada
        pl = con_sesiones(pl, leer() if leer else [])
    except ErrorLectura as e:
        raise ErrorDashboard(f"No se puede leer el plan: {e}.") from None
    try:
        lthr = (bd["metricas"].get("perfil") or {}).get("userData", {}).get("lactateThresholdHeartRate")
        pl["coach"] = entrenador(filas, detalle, pl, lthr)
    except Exception as e:  # el dashboard sale aunque falle el análisis
        log.warning("No se pudo generar el resumen del entrenador (%s)", type(e).__name__)
        pl["coach"] = None
    return filas, detalle, pl


def respuesta(ahora=None, **dependencias):
    try:
        construido = construir(**dependencias)
    except Incompleto as e:
        return respuesta_incompleta(e.estado_datos, e.estado_plan, ahora or datetime.now().astimezone())
    origen = dependencias.get("plan", training_plan)
    leer = getattr(origen, "leer_sesiones", None)
    try:
        sesiones = leer() if leer else []
    except ErrorLectura as e:
        raise ErrorDashboard(f"No se puede leer el plan: {e}.") from None
    return componer_respuesta(*construido, ahora or datetime.now().astimezone(), sesiones)


def respuesta_incompleta(estado_datos, estado_plan, momento):
    """Cuenta nueva o a medias: la misma forma, vacía, y los estados. Sin plan ajeno ni métricas inventadas."""
    return DashboardResponse(
        version=VERSION, generated_at=momento.isoformat(timespec="seconds"), data=[], details={}, plan=None,
        sync=SincronizacionResumen(ultima=None, estado="desconocido"), capabilities=capacidades(),
        estado_datos=estado_datos, estado_plan=estado_plan)


def componer_respuesta(filas, detalle, pl, momento, sesiones=None):
    """La respuesta de /dashboard con datos ya construidos: la usan la API y el snapshot del dashboard (spec 0093)."""
    return DashboardResponse(
        version=VERSION, generated_at=momento.isoformat(timespec="seconds"), data=filas, details=detalle, plan=pl,
        sync=SincronizacionResumen(ultima=pl["sync"], estado="disponible" if pl["sync"] else "desconocido"),
        capabilities=capacidades(), sesiones=list(sesiones or []))
