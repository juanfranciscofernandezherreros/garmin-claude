"""API local (spec 0089, T017; decisiones §1, §4 y §5). Solo en 127.0.0.1:5182.

Arranque: .venv\\Scripts\\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 5182
Aquí se unen las piezas: los routers no conocen la base.
"""
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.api.app import SIN_CABECERA, documentar
from app.api.errors import ApiErrorException, registrar_manejadores
from app.api.router import router
from app.api.security import validar_peticion
from app.config import settings as s
from app.config.logging import configurar
from app.domain.errors import (Conflicto, ErrorDashboard, ErrorLectura, ErrorSincronizacion, NoExiste, PlanAusente,
                               ReglaIncumplida)
from app.domain.identidad import SoloPropietario
from app.repositories import comidas as repo_comidas
from app.repositories import connection
from app.repositories import entrenamientos_pdf as repo_entrenamientos
from app.repositories import huella as repo_huella
from app.repositories import notas as repo_notas
from app.repositories import peso as repo_peso
from app.repositories import plan_garmin as repo_plan_garmin
from app.repositories import seguimiento as repo_seguimiento
from app.services import dashboard_service, plan_service, recalculo_service
from app.services.apuntes_service import Comidas, Notas
from app.services.bascula_service import Bascula
from app.services.dashboard_cache import CacheDashboard
from app.services.importador_pdf_entrenamientos import Importador
from app.services.peso_service import Pesos
from app.services.publicacion_entrenamiento import Publicador
from app.services.sincronizacion_plan import SincronizadorPlan
from app.services.sync_launcher import Sincronizador
from app.services.sync_nube import SincronizadorNube
from app.schemas.errors import ApiError


def _error(estado, codigo, mensaje):
    return JSONResponse(status_code=estado, content=ApiError(code=codigo, message=mensaje).model_dump())


def cuerpo_aceptable(longitud, transferencia):
    """La longitud declarada cabe en el límite. Sin longitud (troceado) no se acepta cuerpo: no se sabría cuándo parar."""
    if longitud is None:
        return transferencia is None
    return longitud.isdigit() and int(longitud) <= s.MAXIMO_CUERPO_BYTES


def calentar(cache, log):
    """Prepara la primera lectura mientras el navegador se abre (spec 0096, P21). Es la misma que haría la primera
    petición, con el mismo cerrojo: si llega una petición mientras tanto, espera ese resultado y no se repite. Un fallo
    no se guarda: la petición siguiente lo intenta de nuevo y lo cuenta ella. Solo se registra el tipo del error."""
    try:
        cache.vistas()
    except Exception as e:  # noqa: BLE001
        log.info("No se ha podido preparar la primera lectura (%s)", type(e).__name__)


def crear_app(dashboard=dashboard_service.respuesta, notas=repo_notas, comidas=repo_comidas, plan=plan_service,
              sincronizar=None, peso=repo_peso, huella=None, importador=None, publicador=None,
              plan_garmin=None, seguimiento=repo_seguimiento):
    """huella(): lo que cambia cuando cambian los datos. Sin ella (y con un dashboard propio) no se cachea."""
    if huella is None and dashboard is dashboard_service.respuesta:
        huella = repo_huella.leer
    log = configurar(s.Ajustes.desde_entorno().nivel_log)
    en_lambda = s.modo_api() == "lambda"  # spec 0103, D2
    _, origenes = s.permitidos()
    @asynccontextmanager
    async def ciclo(_):
        # Conexiones reutilizables solo con la base real y mientras corre el servidor (spec 0096, P12)
        if dashboard is dashboard_service.respuesta:
            connection.iniciar_conjunto()
            # En Lambda no hay navegador que esperar: la primera petición prepara la lectura
            if not en_lambda:
                threading.Thread(target=calentar, args=(app.state.cache, log), daemon=True, name="calentar").start()
        try:
            yield
        finally:
            connection.cerrar_conjunto()

    app = FastAPI(title="API local del dashboard", version="1", docs_url=None, redoc_url=None,
                  openapi_url="/api/v1/openapi.json", lifespan=ciclo)
    app.state.dashboard = dashboard
    app.state.cache = CacheDashboard(lambda: app.state.dashboard(), huella)
    app.state.pesos = Pesos(peso)
    app.state.bascula = Bascula(peso)
    app.state.notas = Notas(notas)
    app.state.comidas = Comidas(comidas)
    app.state.plan = plan
    app.state.seguimiento = seguimiento
    app.state.recalculo = recalculo_service
    app.state.sincronizar = sincronizar or (SincronizadorNube() if en_lambda else Sincronizador())  # D5
    if importador is None:  # D6: en la nube lee el PDF con OpenAI; en el PC, con Ollama
        from app.integrations import ia_openai
        importador = Importador(repo_entrenamientos, ia=ia_openai.interpretar) if en_lambda \
            else Importador(repo_entrenamientos)
    app.state.importador = importador
    if publicador is None:  # D7: en la nube, la sesión de Garmin de sincronizar
        from app.integrations.garmin_entrenamientos import GarminNube
        publicador = Publicador(repo_entrenamientos, garmin=GarminNube()) if en_lambda \
            else Publicador(repo_entrenamientos)
    app.state.publicador = publicador
    app.state.plan_garmin = plan_garmin or SincronizadorPlan(repo_plan_garmin)

    @app.middleware("http")
    async def defensas(request: Request, call_next):
        try:
            validar_peticion(request.headers.get("host"), request.headers.get("origin"),
                             request.headers.get(s.CABECERA_LOCAL),
                             exigir_cabecera=request.url.path not in SIN_CABECERA)
        except ApiErrorException as e:
            return _error(e.status, e.code, e.message)
        if en_lambda and s.solo_desde_el_pc(request.method, request.url.path):
            # Garmin, Ollama y los subprocesos solo desde el PC (D1, excepción E4): ni se leen el cuerpo ni se llaman
            return _error(503, "sin_sincronizar", "Solo desde el PC.")
        if request.method == "POST" and request.url.path == s.RUTA_PDF:
            # Aquí solo lo declarado: el cuerpo lo lee la ruta, contando, para no pasar del límite (spec 0098)
            longitud = request.headers.get("content-length")
            if longitud is None or not longitud.isdigit() or request.headers.get("transfer-encoding"):
                return _error(400, "pdf_no_valido", "Falta el tamaño del fichero.")
            if int(longitud) > s.MAXIMO_PDF_BYTES:
                return _error(413, "demasiado_grande", "El PDF supera los 10 MB.")
        elif request.method in ("POST", "PUT", "PATCH"):
            # Se mira la longitud declarada antes de leer nada: un cuerpo enorme no llega a ocupar memoria (spec 0096, P5-D)
            if not cuerpo_aceptable(request.headers.get("content-length"), request.headers.get("transfer-encoding")):
                return _error(400, "demasiado_grande", "Petición vacía o demasiado grande.")
            if len(await request.body()) > s.MAXIMO_CUERPO_BYTES:
                return _error(400, "demasiado_grande", "Petición vacía o demasiado grande.")
        try:
            respuesta = await call_next(request)
        except Exception as e:  # noqa: BLE001 — el detalle puede llevar datos: solo el tipo
            log.error("Error interno (%s)", type(e).__name__)
            respuesta = _error(500, "interno", "No se ha podido completar.")
        respuesta.headers["Cache-Control"] = "no-store"
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        return respuesta

    # El último añadido es el de fuera: así también los errores llevan las cabeceras CORS
    app.add_middleware(CORSMiddleware, allow_origins=sorted(origenes),
                       allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
                       allow_headers=[s.CABECERA_LOCAL, "Content-Type", "If-None-Match", "Idempotency-Key"], expose_headers=["ETag"])
    registrar_manejadores(app)

    for clase, estado, codigo in ((ReglaIncumplida, 400, "regla"), (NoExiste, 404, "no_existe"),
                                  (PlanAusente, 404, "sin_plan"), (SoloPropietario, 403, "prohibido"),
                                  (Conflicto, 409, "conflicto"), (ErrorSincronizacion, 503, "sin_sincronizar"),
                                  (ErrorDashboard, 503, "sin_datos"), (ErrorLectura, 503, "sin_base")):
        def manejar(request, exc, estado=estado, codigo=codigo):
            return _error(estado, codigo, str(exc))
        app.add_exception_handler(clase, manejar)

    @app.exception_handler(HTTPException)
    async def _http(request: Request, exc: HTTPException):
        mensaje = {404: "No existe.", 405: "Operación no válida."}.get(exc.status_code, "Petición no válida.")
        return _error(exc.status_code, "peticion", mensaje)

    app.include_router(router)
    return documentar(app)


app = crear_app()
