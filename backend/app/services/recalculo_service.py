"""Proponer y aplicar el recálculo (spec 0103): el plan en la base y, solo al aceptar, el calendario de Garmin."""
import time
from datetime import date

from app.domain.calculations.recalculo import pasos_garmin, proponer as calcular
from app.domain.identidad import exigir_propietario
from app.integrations.garmin_plan import Garmin
from app.repositories import connection, garmin_data, seguimiento, training_plan


def _calculo():
    return calcular(training_plan.leer(), garmin_data.leer_todo()["actividades"], seguimiento.listar(),
                    date.today().isoformat())


def _resumen(c, fallos=0):
    return {"estado": c["estado"], "motivo": c["motivo"], "cumplimiento": c["cumplimiento"], "semaforo": c["semaforo"],
            "cambios": [{"fecha": x["fecha"], "antes": x["antes"]["label"], "despues": x["despues"]["label"],
                         "km_antes": x["antes"]["km"], "km_despues": x["despues"]["km"]} for x in c["cambios"]],
            "garmin_fallos": fallos}


def proponer():
    return _resumen(_calculo())


def aplicar(garmin=None):
    exigir_propietario()  # spec 0106 (T038): escribe el plan y Garmin; nunca una cuenta ordinaria
    c = _calculo()
    if not c["cambios"]:
        return _resumen(c)
    garmin = garmin or Garmin()
    api = garmin.conectar()  # antes de tocar el plan: sin Garmin no se cambia nada
    calendario = {}
    for anio, mes in sorted({(int(x["fecha"][:4]), int(x["fecha"][5:7])) for x in c["cambios"]}):
        for e in garmin.calendario(api, anio, mes):
            if e.get("itemType") == "workout":
                calendario.setdefault((str(e.get("date"))[:10], e.get("title")), set()).add(e.get("workoutId"))
    for x in c["cambios"]:
        training_plan.cambiar("dias", x["fecha"], x["despues"])
    for w in c["semanas"]:
        training_plan.cambiar("semanas", str(w["n"]), w)
    fallos = 0
    for x in c["cambios"]:
        fecha, antes, despues = x["fecha"], x["antes"], x["despues"]
        try:
            # Primero la nueva: si Garmin falla, queda la de antes y no un día vacío
            nueva = garmin.subir(api, despues["label"][:120], pasos_garmin(despues))
            garmin.programar(api, nueva, fecha)
            for vieja in calendario.get((fecha, antes["label"][:120]), ()):
                api.delete_workout(vieja)
                _olvidar_copia(vieja)
        except Exception:  # noqa: BLE001 — el detalle puede llevar datos de la cuenta
            fallos += 1
        time.sleep(1)
    return _resumen(c, fallos)


def _olvidar_copia(garmin_id):
    """Quita la copia que «Sincronizar» hubiera guardado de la sesión borrada."""
    con = connection.conectar()
    try:
        con.run("DELETE FROM garmin.plan_sesiones WHERE user_id = :u AND garmin_id = :g",
                u=connection.usuario_actual(con), g=str(garmin_id))
    finally:
        con.close()
