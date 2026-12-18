"""Router raíz /api/v1 (specs 0089 y 0091)."""
from fastapi import APIRouter

from app.api.app import errores
from app.api.v1 import (bascula, comidas, cuenta, dashboard, entrenamientos_pdf, garmin_personal, notas, peso, plan,
                        plan_garmin, recalculo, seguimiento, sync, vistas)

router = APIRouter(prefix="/api/v1")
router.include_router(dashboard.router, responses=errores(403, 422, 500, 503))
router.include_router(vistas.router, responses=errores(403, 500, 503))
router.include_router(notas.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(comidas.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(peso.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(bascula.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(plan.router, responses=errores(400, 403, 409, 422, 500, 503))
router.include_router(plan_garmin.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(recalculo.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(seguimiento.router, responses=errores(400, 403, 422, 500, 503))
router.include_router(sync.router, responses=errores(400, 403, 409, 422, 500, 503))
router.include_router(garmin_personal.router, responses=errores(400, 403, 422, 500, 503))  # spec 0107
router.include_router(entrenamientos_pdf.router, responses=errores(400, 403, 409, 422, 500, 503))
router.include_router(cuenta.router, responses=errores(400, 403, 422, 500, 503))  # spec 0106
