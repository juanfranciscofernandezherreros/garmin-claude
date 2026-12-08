"""GET /api/v1/dashboard y /health (specs 0089, 0090 y 0091)."""
from typing import Annotated, Optional

from fastapi import APIRouter, Header, Request, Response

from app.schemas.dashboard import DashboardResponse, HealthResponse

router = APIRouter()


@router.get("/health", tags=["estado"], response_model=HealthResponse)
def health():
    return {"status": "ok", "api_version": "v1"}


@router.get("/dashboard", tags=["dashboard"], response_model=DashboardResponse,
            responses={304: {"description": "Sin cambios desde la marca de If-None-Match"}})
def dashboard(request: Request, response: Response, fresco: bool = False,
              if_none_match: Annotated[Optional[str], Header()] = None):
    marca, datos = request.app.state.cache.dashboard(fresco, if_none_match)
    if datos is None:
        return Response(status_code=304, headers={"ETag": marca})
    if marca:
        response.headers["ETag"] = marca
    return datos
