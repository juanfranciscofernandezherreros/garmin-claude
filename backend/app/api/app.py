"""Documentación de la API (spec 0089, T041): OpenAPI generado y Swagger local en /api/v1/docs.

La aplicación la crea app.main (decisiones §3); aquí solo se describe. Swagger usa los dos ficheros que ya están en
el proyecto (spec 0050), con rutas fijas y sin internet. Desde la página solo se puede consultar: una escritura lleva
como origen la propia API, que no es un origen permitido (decisiones §4).
"""
from pathlib import Path

from fastapi import APIRouter
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import TypeAdapter

from app.config import settings as s
from app.schemas.errors import ApiError
from app.schemas.formas import PROPIEDADES

VERSION_API = "1"
SWAGGER = Path(__file__).resolve().parents[0] / "vendor" / "swagger-ui"
RUTA_DOCS = "/api/v1/docs"
# La página y sus dos ficheros no llevan datos: el navegador no puede ponerles la cabecera local
SIN_CABECERA = frozenset({RUTA_DOCS, RUTA_DOCS + "/swagger-ui-bundle.js", RUTA_DOCS + "/swagger-ui.css"})
ETIQUETAS = [
    {"name": "estado", "description": "Si la API responde, sin datos personales."},
    {"name": "dashboard", "description": "Los datos de las diez pestañas."},
    {"name": "vistas", "description": "Resultados calculados que la página solo pinta."},
    {"name": "notas", "description": "Notas del usuario."},
    {"name": "recalculo", "description": "Recalcular las dos semanas siguientes."},
    {"name": "seguimiento", "description": "Registro diario de entrenamiento y recuperación."},
    {"name": "comidas", "description": "Agenda de comidas."},
    {"name": "peso", "description": "Pesajes de Garmin y apuntados a mano."},
    {"name": "bascula", "description": "Mediciones de composición corporal."},
    {"name": "plan", "description": "Plan de entrenamiento, con control de versión e historial."},
    {"name": "sync", "description": "Sincronización con Garmin: solo lectura de Garmin y sin parámetros."},
    {"name": "entrenamientos", "description": "PDF mensual leído en este ordenador y, solo al confirmar, una sesión en Garmin."},
    {"name": "plan-garmin", "description": "Guardar en el plan los entrenamientos del calendario de Garmin. No escribe en Garmin."},
]
_DESCRIPCION_ERROR = {400: "Petición o regla no válida", 403: "Origen, host o cabecera no permitidos",
                      404: "El recurso no existe", 413: "El PDF es demasiado grande", 409: "Ha cambiado o ya está en marcha",
                      422: "Datos que no cumplen el esquema", 500: "Error interno", 503: "Dependencia no disponible"}


def errores(*estados):
    """Respuestas de error de una ruta, todas con la forma ApiError."""
    return {e: {"model": ApiError, "description": _DESCRIPCION_ERROR[e]} for e in estados}


PAGINA = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>API local del dashboard</title>
<link rel="stylesheet" href="{RUTA_DOCS}/swagger-ui.css">
<style>
:root{{color-scheme:light}}
body{{margin:0;background:#fff;overflow-x:hidden}}
.aviso{{font:14px system-ui,sans-serif;margin:0;padding:10px 16px;background:#fff4d6;color:#5c4400;border-bottom:1px solid #e6cf8a}}
.swagger-ui .wrapper{{padding:0 16px;box-sizing:border-box;max-width:100%}}
.swagger-ui .opblock .opblock-summary{{flex-wrap:wrap}}
.swagger-ui .opblock .opblock-summary-path{{word-break:break-all}}
.swagger-ui table{{display:block;overflow-x:auto}}
.swagger-ui pre{{max-width:100%;overflow-x:auto}}
</style></head><body>
<p class="aviso">Las consultas enseñan tus datos reales. Desde aquí no se puede escribir: la API solo admite escrituras del dashboard.</p>
<div id="swagger-ui"></div>
<script src="{RUTA_DOCS}/swagger-ui-bundle.js"></script>
<script>
SwaggerUIBundle({{
  url: "/api/v1/openapi.json", dom_id: "#swagger-ui", validatorUrl: null, deepLinking: true,
  requestInterceptor: function (r) {{ r.headers["{s.CABECERA_LOCAL}"] = "{s.VALOR_CABECERA_LOCAL}"; return r; }}
}});
</script></body></html>"""

router = APIRouter(include_in_schema=False)


@router.get(RUTA_DOCS)
def pagina():
    return HTMLResponse(PAGINA)


@router.get(RUTA_DOCS + "/swagger-ui-bundle.js")
def codigo():
    return FileResponse(SWAGGER / "swagger-ui-bundle.js", media_type="text/javascript; charset=utf-8")


@router.get(RUTA_DOCS + "/swagger-ui.css")
def estilos():
    return FileResponse(SWAGGER / "swagger-ui.css", media_type="text/css; charset=utf-8")


def _sin_nulos(nodo):
    """El esquema como lo escribe FastAPI en las rutas: sin los «default: null»."""
    if isinstance(nodo, dict):
        return {k: _sin_nulos(v) for k, v in nodo.items() if v is not None}
    return [_sin_nulos(v) for v in nodo] if isinstance(nodo, list) else nodo


def describir_datos(api):
    """Pone en el OpenAPI la forma de los datos que las respuestas declaran como objetos (spec 0093).

    Solo cambia el documento: ni la validación ni lo que devuelven las rutas."""
    componentes = api.setdefault("components", {}).setdefault("schemas", {})
    propias = set()
    for respuesta, propiedades in PROPIEDADES.items():
        for nombre, tipo in propiedades.items():
            esquema = TypeAdapter(tipo).json_schema(ref_template="#/components/schemas/{model}")
            definiciones = esquema.pop("$defs", {})
            if "properties" in esquema:  # una forma con nombre va como componente, para poder nombrar su tipo
                definiciones[tipo.__name__] = esquema
                esquema = {"$ref": f"#/components/schemas/{tipo.__name__}"}
            for clave, definicion in definiciones.items():
                # Una forma que ya documenta una ruta (los pasos de la 0099) se comparte si es idéntica
                if clave in componentes and clave not in propias and componentes[clave] != _sin_nulos(definicion):
                    raise RuntimeError(f"OpenAPI: «{clave}» ya existe; cambia el nombre en schemas/formas.py")
                if clave in componentes and clave not in propias:
                    continue  # es de una ruta: se queda como está
                componentes[clave] = definicion
                propias.add(clave)
            componentes[respuesta]["properties"][nombre] = esquema


def documentar(app):
    """Añade la página de Swagger y completa el OpenAPI generado con el servidor, las etiquetas y la cabecera local."""
    app.include_router(router)

    def openapi():
        if app.openapi_schema is None:
            api = get_openapi(title=app.title, version=VERSION_API, routes=app.routes, tags=ETIQUETAS,
                              servers=[{"url": f"http://{s.HOST}:{s.PUERTO_API}"}],
                              description="API local del dashboard. Solo en este ordenador.")
            api.setdefault("components", {})["securitySchemes"] = {
                "cabeceraLocal": {"type": "apiKey", "in": "header", "name": s.CABECERA_LOCAL,
                                  "description": f"Siempre «{s.VALOR_CABECERA_LOCAL}»: no es una credencial."}}
            api["security"] = [{"cabeceraLocal": []}]
            describir_datos(api)
            app.openapi_schema = api
        return app.openapi_schema

    app.openapi = openapi
    return app
