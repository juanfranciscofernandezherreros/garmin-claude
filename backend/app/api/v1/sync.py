"""Sincronizar con Garmin (spec 0089, T028): lanza la política fija del dashboard."""
from typing import Optional

from fastapi import APIRouter, Request

from app.schemas.sync import SyncPeticion, SyncResponse

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("", response_model=SyncResponse)
def sincronizar(request: Request, peticion: Optional[SyncPeticion] = None):
    return request.app.state.sincronizar()
