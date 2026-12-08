"""Errores de la API (spec 0089, T006). Sin dependencias de FastAPI: los manejadores se registran aparte."""
from app.schemas.errors import ApiError


class ApiErrorException(Exception):
    def __init__(self, status, code, message, field_errors=None, request_id=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.field_errors = field_errors
        self.request_id = request_id

    def cuerpo(self):
        return ApiError(code=self.code, message=self.message, request_id=self.request_id,
                        field_errors=self.field_errors).model_dump()


def registrar_manejadores(app):
    """Convierte ApiErrorException y los errores de validación de FastAPI al formato ApiError."""
    from fastapi import Request
    from fastapi.exceptions import RequestValidationError
    from fastapi.responses import JSONResponse

    @app.exception_handler(ApiErrorException)
    async def _api(request: Request, exc: ApiErrorException):
        return JSONResponse(status_code=exc.status, content=exc.cuerpo())

    @app.exception_handler(RequestValidationError)
    async def _validacion(request: Request, exc: RequestValidationError):
        campos = {".".join(str(p) for p in e["loc"]): e["msg"] for e in exc.errors()}
        error = ApiError(code="validacion", message="Datos no válidos.", field_errors=campos)
        return JSONResponse(status_code=422, content=error.model_dump())
    return app
