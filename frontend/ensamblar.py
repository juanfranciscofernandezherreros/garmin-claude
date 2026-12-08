"""Monta la página del dashboard a partir de frontend/src/ y ui/*.js (spec 0089, T019). Solo une ficheros: no calcula
ni lee datos.

Lo usan build_dashboard.py (la página de siempre, con los datos dentro) y el frontend conectado
(construir_dist(), que deja en frontend/dist/ una página vacía que pide los datos a la API).
"""
from pathlib import Path

SRC = Path(__file__).parent / "src"
UI = Path(__file__).parent.parent / "ui"

# El código de la página, en este orden: son trozos de un mismo <script>
PAGINA_JS = (
    "components/base.js", "components/graficos.js", "pages/resumen.js", "pages/hoy.js", "pages/forma.js",
    "pages/actividad.js", "components/detalle.js", "pages/comparar.js", "pages/plan.js", "pages/agenda.js",
    "pages/nutricion-calendario.js", "pages/articulos.js", "pages/nutricion.js", "pages/peso.js",
    "pages/apuntes.js", "components/navegacion.js",
)
# Cálculos compartidos con la app nativa (specs 0033 y 0034): cada marca de la página se cambia por su fichero de ui/.
# Mientras dure el traslado por fases, el frontend los usa desde ahí, sin copias.
LOGICA_UI = ("formato", "agenda", "nutricion", "notas", "articulos", "comidas", "tipos", "actividad", "comparar",
             "forma", "resumen", "salud", "peso", "plan")


def _leer(ruta):
    return ruta.read_text(encoding="utf-8")


def plantilla():
    """La página sin datos y sin la lógica de ui/: HTML, estilos y código de la página."""
    html = _leer(SRC / "pages" / "plantilla.html")
    pagina_js = "".join(_leer(SRC / f) for f in PAGINA_JS)
    return (html.replace("/*__CSS__*/\n", _leer(SRC / "styles" / "dashboard.css"), 1)
            .replace("/*__PAGINA_JS__*/\n", pagina_js, 1))


def con_logica(texto):
    for nombre in LOGICA_UI:
        texto = texto.replace(f"/*__{nombre.upper()}_JS__*/", _leer(UI / f"{nombre}.js").rstrip("\n"), 1)
    return texto


def con_diseno_movil(html):
    """Estilos y comportamiento móvil, al final de la página (la web y la APK usan los mismos)."""
    assert html.count("</style></head>") == 1 and html.endswith("</script></body></html>")
    html = html.replace("</style></head>", _leer(SRC / "styles" / "mobile.css") + "</style></head>", 1)
    return html[: -len("</body></html>")] + "<script>" + _leer(SRC / "components" / "mobile.js") + "</script></body></html>"
