"""Comprobar la clave personal de Garmin (spec 0107): solo la cuenta propietaria; no escribe nada."""
from typing import Optional

from fastapi import APIRouter

from app.schemas.garmin_personal import ComprobacionPeticion, ComprobacionResponse
from app.services import garmin_personal_service

router = APIRouter(prefix="/garmin-personal", tags=["sync"])


@router.post("/comprobacion", response_model=ComprobacionResponse)
def comprobar(peticion: Optional[ComprobacionPeticion] = None):
    return garmin_personal_service.comprobar()
