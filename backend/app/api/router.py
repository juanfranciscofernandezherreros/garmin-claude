"""Router raíz /api/v1 (spec 0089, T017)."""
from fastapi import APIRouter

from app.api.app import errores
from app.api.v1 import comidas, dashboard, notas, plan, sync, vistas

router = APIRouter(prefix="/api/v1")
router.include_router(dashboard.router, responses=errores(403, 500, 503))
router.include_router(vistas.router, responses=errores(403, 500, 503))
router.include_router(notas.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(comidas.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(plan.router, responses=errores(400, 403, 409, 422, 500, 503))
router.include_router(sync.router, responses=errores(400, 403, 409, 422, 500, 503))
