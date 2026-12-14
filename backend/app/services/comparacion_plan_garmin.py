"""Comparar PLAN con la copia de Garmin (spec 0100). Solo lee la base local y guarda la comparación; no llama a Garmin."""
from app.domain.calculations import comparacion_plan as cp
from app.domain.errors import ReglaIncumplida

CAMBIADA = "Ha cambiado desde la comparación: vuelve a comparar."


def _lado(sesion, cancelada):
    if sesion is None:
        return None
    return {"fecha": sesion["fecha"], "titulo": sesion["titulo"], "deporte": sesion["deporte"],
            "conPasos": sesion["pasos"] is not None, "cancelada": cancelada}


def vigente(diferencia, local, garmin):
    """Los dos lados siguen como cuando se comparó."""
    return (diferencia["huella_local"] == (cp.estado_local(local) if local else None)
            and diferencia["huella_garmin"] == (cp.estado_garmin(garmin) if garmin else None))


class Comparador:
    def __init__(self, plan, registro):
        """plan: repositories.plan_garmin; registro: repositories.sincronizacion_plan."""
        self.plan, self.registro = plan, registro

    def comparar(self, desde, hasta):
        desde, hasta = str(desde), str(hasta)
        if not self.plan.cubre(desde, hasta):
            raise ReglaIncumplida("Descarga primero el calendario de Garmin de ese intervalo.")
        diferencias = cp.comparar(self.plan.locales(desde, hasta), self.plan.copia(desde, hasta),
                                  self.registro.anteriores())
        self.registro.guardar_diferencias(desde, hasta, diferencias)
        return self.actuales()

    def lados(self, diferencia):
        local = self.plan.local(diferencia["local_id"]) if diferencia["local_id"] else None
        garmin = self.plan.copia_por_id(diferencia["copia_id"]) if diferencia["copia_id"] else None
        return local, garmin

    def actuales(self):
        """La última comparación, con las decisiones que caben. No recalcula ni escribe."""
        filas = self.registro.diferencias()
        if not filas:
            ultima = self.registro.ultima_comparacion()
            return {"desde": ultima and ultima["desde"], "hasta": ultima and ultima["hasta"],
                    "comparadaEn": ultima and ultima["comparadaEn"], "actualizada": True, "diferencias": []}
        desde, hasta = filas[0]["desde"], filas[0]["hasta"]
        locales = {s["id"]: s for s in self.plan.locales(desde, hasta)}
        copia = {s["id"]: s for s in self.plan.copia(desde, hasta)}
        compartidos = cp.compartidos(copia.values())
        cubierta = self.plan.cubre(desde, hasta)
        salida = []
        for d in filas:
            local, garmin = locales.get(d["local_id"]), copia.get(d["copia_id"])
            if vigente(d, local, garmin):
                compartido = bool(garmin and garmin["garmin_id"] in compartidos)
                opciones, bloqueo = cp.opciones(d["tipo"], d["motivo"], local, garmin, compartido)
            else:
                opciones, bloqueo = [], CAMBIADA
            salida.append({"id": d["id"], "tipo": d["tipo"], "motivo": cp.MOTIVOS[d["motivo"]],
                           "local": _lado(local, bool(local and local["cancelada"])),
                           "garmin": _lado(garmin, bool(garmin and cp.cancelada_en_garmin(garmin["titulo"]))),
                           "decision": d["decision"], "sugerida": d["sugerida"], "opciones": opciones,
                           "bloqueo": bloqueo})
        return {"desde": desde, "hasta": hasta, "comparadaEn": max(d["comparada_en"] for d in filas),
                "actualizada": bool(cubierta and cubierta["actualizada"]), "diferencias": salida}
