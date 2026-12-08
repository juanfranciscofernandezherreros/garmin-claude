"""Reglas de los pesajes a mano (specs 0041 y 0091): las mismas para la API y para app/cli/datos.py."""
from datetime import date

from app.domain.errors import NoExiste, ReglaIncumplida
from app.repositories import peso as repositorio
from app.services.apuntes_service import fecha_valida

MINIMO, MAXIMO = 30, 250


def fecha_pasada(fecha, hoy):
    fecha = fecha_valida(fecha)
    if fecha > hoy().isoformat():
        raise ReglaIncumplida("No se apunta un peso de un día que no ha llegado.")
    return fecha


class Pesos:
    NO_EXISTE = "No hay ningún pesaje a mano ese día."

    def __init__(self, repo=repositorio, hoy=date.today):
        self.repo, self.hoy = repo, hoy

    def listar(self):
        return self.repo.listar()

    def poner(self, fecha, kg):
        fecha, kg = fecha_pasada(fecha, self.hoy), round(float(kg), 1)
        if not MINIMO <= kg <= MAXIMO:
            raise ReglaIncumplida(f"El peso debe estar entre {MINIMO} y {MAXIMO} kg.")
        self.repo.poner(fecha, kg)
        return {"fecha": fecha, "origen": "manual", "kg": kg}

    def borrar(self, fecha):
        fecha = fecha_valida(fecha)
        if not self.repo.quitar(fecha):
            raise NoExiste(self.NO_EXISTE)
        return {"fecha": fecha}
