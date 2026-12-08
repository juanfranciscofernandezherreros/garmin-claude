"""Router raíz /api/v1 (spec 0089, T017)."""
from fastapi import APIRouter

from app.api.v1 import comidas, dashboard, notas, plan, sync

router = APIRouter(prefix="/api/v1")
router.include_router(dashboard.router)
router.include_router(notas.router)
router.include_router(comidas.router)
router.include_router(plan.router)
router.include_router(sync.router)
