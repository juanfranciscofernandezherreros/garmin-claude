"""Borrador del plan propio (spec 0106, T029 y T030). Valida cada cambio parcial y publica solo con confirmación.

Una cuenta nueva no tiene plan ni borrador: no se le crea nada por defecto ni se le exige un objetivo de peso para
existir. El borrador se publica entero, validado como cualquier plan, en una transacción (training_plan).
"""
import json

from app.domain import plan_formato as formato
from app.domain.errors import ReglaIncumplida
from app.repositories import plan_borradores, training_plan
from app.services import plan_service

MAXIMO_ENTRADA = 20_000  # bytes de JSON de una entrada, como el resto de cuerpos


def leer(repo=plan_borradores):
    return repo.leer()


def poner(seccion, clave, datos, version_esperada, repo=plan_borradores):
    if seccion not in formato.SECCIONES:
        raise ReglaIncumplida("Esa sección del plan no existe.")
    if len(json.dumps(datos, ensure_ascii=False).encode("utf-8")) > MAXIMO_ENTRADA:
        raise ReglaIncumplida("La entrada es demasiado grande.")
    return repo.poner(seccion, clave, datos, version_esperada)


def quitar(seccion, clave, version_esperada, repo=plan_borradores):
    return repo.quitar(seccion, clave, version_esperada)


def borrar(version_esperada, repo=plan_borradores):
    return repo.borrar(version_esperada)


def publicar(version_borrador, version_plan, repo=training_plan):
    """Publica el borrador como plan propio. Devuelve la versión del plan, como el resto de cambios del plan."""
    plan = repo.publicar_borrador(version_borrador, version_plan, plan_service.version)
    return {"version": plan_service.version(plan)}
