"""Reglas de notas y comidas (spec 0089, T017): las mismas y con los mismos mensajes que notas_local.py."""
from datetime import date

from app.config.settings import MAXIMO_TEXTO
from app.domain.errors import NoExiste, ReglaIncumplida


def texto_valido(texto):
    if not 1 <= len(texto.strip()) <= MAXIMO_TEXTO:
        raise ReglaIncumplida(f"El texto debe tener entre 1 y {MAXIMO_TEXTO} caracteres.")
    return texto.strip()


def fecha_valida(fecha):
    try:
        return date.fromisoformat(fecha).isoformat()
    except ValueError:
        raise ReglaIncumplida("La fecha no es válida.") from None


def momento_valido(momento):
    """1 desayuno … 5 cena, 6 otro (spec 0064)."""
    if not 1 <= momento <= 6:
        raise ReglaIncumplida("El momento del día no es válido.")
    return momento


def _unico(filas, mensaje):
    if not filas:
        raise NoExiste(mensaje)
    return filas[0]


class Notas:
    NO_EXISTE = "Esa nota ya no existe."

    def __init__(self, repositorio):
        self.repo = repositorio

    def listar(self):
        return self.repo.listar()

    def crear(self, fecha, texto):
        return self.repo.crear(fecha_valida(fecha), texto_valido(texto))[0]

    def cambiar(self, nota_id, texto):
        return _unico(self.repo.cambiar(nota_id, texto_valido(texto)), self.NO_EXISTE)

    def borrar(self, nota_id):
        return _unico(self.repo.borrar(nota_id), self.NO_EXISTE)


class Comidas:
    NO_EXISTE = "Ese apunte ya no existe."

    def __init__(self, repositorio, hoy=date.today):
        self.repo, self.hoy = repositorio, hoy

    def listar(self):
        return self.repo.listar()

    def crear(self, fecha, momento, texto):
        fecha = fecha_valida(fecha)
        if fecha > self.hoy().isoformat():
            raise ReglaIncumplida("No se apuntan comidas de días que no han llegado.")
        return self.repo.crear(fecha, momento_valido(momento), texto_valido(texto))[0]

    def cambiar(self, comida_id, momento, texto):
        return _unico(self.repo.cambiar(comida_id, momento_valido(momento), texto_valido(texto)), self.NO_EXISTE)

    def borrar(self, comida_id):
        return _unico(self.repo.borrar(comida_id), self.NO_EXISTE)
