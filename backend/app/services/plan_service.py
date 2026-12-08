"""El plan como caso de uso (spec 0089, T027): leerlo resuelto y cambiar una entrada con control de versión.

La validación es la de siempre (el plan entero antes de escribir) y el historial lo guarda la base. La versión es la
huella del plan sin resolver: no hace falta ningún cambio en las tablas.
"""
import contextlib
import hashlib
import io
import json

from app.domain import plan_formato as formato
from app.domain.errors import Conflicto, NoExiste
from app.repositories import training_plan

CAMBIADO = "El plan ha cambiado desde que se leyó: vuelve a leerlo antes de guardar."


def version(plan):
    texto = json.dumps(plan, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def leer(repo=training_plan):
    plan = repo.leer()
    resuelto = repo.resolver(plan)
    return {"version": version(plan), "plan": {seccion: resuelto[seccion] for seccion in formato.SECCIONES}}


def _con_version(version_esperada, repo, tambien=None):
    """Las dos comprobaciones que van dentro de la escritura: la versión y, si hace falta, otra."""
    def antes(actual):
        if version(actual) != version_esperada:
            raise Conflicto(CAMBIADO)
        if tambien:
            tambien(actual)

    def validar(plan):
        # El validador escribe el detalle por la salida estándar: en la API no debe quedar en ningún registro
        with contextlib.redirect_stdout(io.StringIO()):
            return repo.es_valido(plan)

    return {"antes": antes, "validar": validar}


def cambiar(seccion, clave, datos, version_esperada, repo=training_plan):
    """Crea o reemplaza una entrada."""
    return {"version": version(repo.cambiar(seccion, clave, datos, **_con_version(version_esperada, repo)))}


def borrar(seccion, clave, version_esperada, repo=training_plan):
    """Borra una entrada; la base guarda la anterior en el historial."""
    def existe(actual):
        valor = actual[seccion]
        claves = [formato.clave_de(seccion, x) for x in valor] if isinstance(valor, list) else valor
        if clave not in claves:
            raise NoExiste("Esa entrada del plan no existe.")

    plan = repo.cambiar(seccion, clave, borrar=True, **_con_version(version_esperada, repo, existe))
    return {"version": version(plan)}
