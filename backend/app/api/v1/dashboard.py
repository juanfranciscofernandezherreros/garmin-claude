"""GET /api/v1/dashboard y /health (spec 0089, T017)."""
import threading

from fastapi import APIRouter, Request

from app.schemas.dashboard import DashboardResponse

router = APIRouter()
# La construcción redirige la salida estándar: de una en una
_cerrojo = threading.Lock()


@router.get("/health", tags=["estado"])
def health():
    return {"status": "ok", "api_version": "v1"}


@router.get("/dashboard", tags=["dashboard"], response_model=DashboardResponse)
def dashboard(request: Request):
    with _cerrojo:
        return request.app.state.dashboard()
