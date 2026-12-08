"""Reglas de la báscula (specs 0060 y 0091): los límites son los de la tabla. El peso queda también como pesaje a mano."""
from datetime import date

from app.domain.errors import NoExiste, PlanError, ReglaIncumplida
from app.repositories import peso as repositorio
from app.repositories.garmin_data import valores_bascula
from app.services.apuntes_service import fecha_valida
from app.services.peso_service import fecha_pasada


class Bascula:
    NO_EXISTE = "No hay ninguna medición ese día."

    def __init__(self, repo=repositorio, hoy=date.today):
        self.repo, self.hoy = repo, hoy

    def listar(self):
        return self.repo.listar_bascula()

    def poner(self, fecha, campos):
        """Apunta o completa la medición; los campos que no llegan se conservan."""
        fecha = fecha_pasada(fecha, self.hoy)
        pares = [f"{c}={v}" for c, v in campos.items() if v is not None]
        if not pares:
            raise ReglaIncumplida("Indica al menos un valor de la báscula.")
        try:
            valores = valores_bascula(pares)
        except PlanError as e:  # aquí es un dato no válido, no un fallo de la base
            raise ReglaIncumplida(str(e)) from None
        self.repo.poner_bascula(fecha, valores)
        return next(m for m in self.repo.listar_bascula() if m["fecha"] == fecha)

    def borrar(self, fecha):
        """Borra la medición; el pesaje a mano de ese día se conserva."""
        fecha = fecha_valida(fecha)
        if not self.repo.quitar_bascula(fecha):
            raise NoExiste(self.NO_EXISTE)
        return {"fecha": fecha}
