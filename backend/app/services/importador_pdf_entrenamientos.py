"""Leer el PDF mensual (spec 0098): un calendario con las columnas L M X J V S D y un entrenamiento bajo cada día.

La fecha de una sesión sale de su casilla (fila, columna y título del mes), nunca del orden en que se extrae el texto, y
se comprueba con el día de la semana; si no cuadra, no se propone fecha. El PDF y su texto solo existen en memoria: se
guarda la sesión estructurada y los extractos que la respaldan.
"""
import io
import logging
import re
import unicodedata
import uuid
from dataclasses import dataclass, field
from datetime import date, timedelta

from pydantic import TypeAdapter, ValidationError

from app.integrations import ollama_local
from app.schemas.entrenamientos_pdf import MAXIMO_PASOS, PasoSesion

LETRAS = ("L", "M", "X", "J", "V", "S", "D")
NOMBRES_DIA = ("LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO", "DOMINGO")
MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre")
MAXIMO_TEXTO_CASILLA = 2000
MAXIMO_SESIONES = 100
FIN_CALENDARIO = re.compile(r"^(leyenda|notas?\b|observaciones|importante|ritmos?\b|zonas\b|recordad)", re.I)
_PASOS = TypeAdapter(list[PasoSesion])

AVISOS = {
    "fecha_ausente": "No se ha podido saber la fecha: indícala antes de crear.",
    "texto_ambiguo": "El texto de esta casilla no está claro: compáralo con el PDF.",
    "sin_respaldo": "Se ha quitado algún dato que no aparece en el PDF.",
    "sin_pasos": "No se han podido sacar los pasos de esta sesión.",
    "deporte_no_compatible": "No es una sesión de carrera: no se puede crear.",
    "estructura_no_compatible": "La estructura de esta sesión no se puede representar: no se puede crear.",
}
NO_COMPATIBLES = ("deporte_no_compatible", "estructura_no_compatible")


class PdfNoValido(Exception):
    """El fichero no es un PDF legible con un calendario mensual."""


class SinSesiones(Exception):
    """El calendario se ha leído, pero no hay ninguna sesión estructurable."""


@dataclass
class Casilla:
    pagina: int
    fila: int
    columna: int
    fecha: date | None
    lineas: list = field(default_factory=list)
    ambigua: bool = False

    @property
    def texto(self):
        return "\n".join(self.lineas)[:MAXIMO_TEXTO_CASILLA]


def extraer_paginas(datos):
    """El texto de cada página, en orden y con su disposición (columnas como espacios)."""
    from pypdf import PdfReader
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)  # sus avisos pueden repetir contenido del documento
    if not datos.startswith(b"%PDF-"):
        raise PdfNoValido("El fichero no es un PDF.")
    try:
        lector = PdfReader(io.BytesIO(datos))
        if lector.is_encrypted:
            raise PdfNoValido("El PDF está protegido con contraseña.")
        paginas = [p.extract_text(extraction_mode="layout") or "" for p in lector.pages]
    except PdfNoValido:
        raise
    except Exception:  # noqa: BLE001 — un PDF dañado puede fallar de muchas formas; el detalle no se cuenta
        raise PdfNoValido("El PDF está dañado o no se puede leer.") from None
    if not any(p.strip() for p in paginas):
        raise PdfNoValido("El PDF no tiene texto legible (¿está escaneado?).")
    return paginas


def _sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def _cabecera(linea):
    """Los centros de las siete columnas si la línea es la cabecera de días."""
    fichas = list(re.finditer(r"\S+", linea))
    for i in range(len(fichas) - 6):
        siete = tuple(_sin_acentos(f[0]).upper() for f in fichas[i:i + 7])
        if siete in (LETRAS, NOMBRES_DIA):
            return [(f.start() + f.end()) / 2 for f in fichas[i:i + 7]]
    return None


class _Columnas:
    def __init__(self, centros):
        self.centros = centros
        self.ancho = (centros[-1] - centros[0]) / 6
        medios = [(a + b) / 2 for a, b in zip(centros, centros[1:])]
        self.bordes = [centros[0] - self.ancho / 2, *medios, centros[-1] + self.ancho / 2]

    def de(self, posicion):
        for i in range(7):
            if posicion < self.bordes[i + 1]:
                return i
        return 6


def _numeros(linea, columnas):
    """{columna: día} si la línea es la fila de números de una semana."""
    fichas = list(re.finditer(r"\S+", linea))
    if len(fichas) < 3 or not all(f[0].isdigit() and 1 <= int(f[0]) <= 31 for f in fichas):
        return None
    dias = {columnas.de((f.start() + f.end()) / 2): int(f[0]) for f in fichas}
    return dias if len(dias) == len(fichas) else None


def _mes_y_anio(lineas):
    texto = _sin_acentos("\n".join(lineas)).lower()
    meses = {m for m in MESES if re.search(rf"\b{m}\b", texto)}
    anios = set(re.findall(r"\b(20\d\d)\b", texto))
    return (MESES.index(meses.pop()) + 1 if len(meses) == 1 else None,
            int(anios.pop()) if len(anios) == 1 else None)


def _lunes(dias, mes, anio, anterior, primera):
    """El lunes de la fila, o None si los números no cuadran con el calendario."""
    if anterior:
        lunes = anterior + timedelta(days=7)
    else:
        if not (primera and mes and anio):  # una fila que no cuadra deja sin fecha las siguientes
            return None
        columna, dia = min(dias.items())
        m, a = mes, anio
        if dia > 20:  # la primera semana empieza en el mes anterior
            m, a = (12, anio - 1) if mes == 1 else (mes - 1, anio)
        try:
            lunes = date(a, m, dia) - timedelta(days=columna)
        except ValueError:
            return None
    cuadra = lunes.weekday() == 0 and all((lunes + timedelta(days=c)).day == d for c, d in dias.items())
    return lunes if cuadra else None


def casillas(paginas):
    """Las casillas con texto de todos los calendarios del documento, en orden de página, fila y columna."""
    resultado, columnas, mes, anio, lunes, fila = [], None, None, None, None, 0
    for numero, pagina in enumerate(paginas, 1):
        lineas = pagina.splitlines()
        inicio = 0
        for i, linea in enumerate(lineas):
            centros = _cabecera(linea)
            if centros:
                columnas, inicio = _Columnas(centros), i + 1
                m, a = _mes_y_anio(lineas[:i])
                mes, anio = m or mes, a or anio
                break
        if not columnas:
            continue
        semana, huecos, con_texto = {}, 0, False
        filas = [i for i in range(inicio, len(lineas)) if _numeros(lineas[i], columnas)]
        for i in range(filas[0] if filas else len(lineas), len(lineas)):
            if i in filas:
                dias = _numeros(lineas[i], columnas)
                lunes = _lunes(dias, mes, anio, lunes, fila == 0)
                fila += 1
                semana = {c: Casilla(numero, fila, c, lunes + timedelta(days=c) if lunes else None) for c in range(7)}
                resultado.extend(semana.values())
                huecos, con_texto = 0, False
                continue
            trozos = list(re.finditer(r"\S+(?: \S+)*", lineas[i]))
            if not trozos:
                huecos += 1
                continue
            ultima = i > filas[-1]
            if ultima and (FIN_CALENDARIO.match(trozos[0][0]) or (con_texto and huecos >= 4)
                           or any(t.end() - t.start() > columnas.ancho * 2.2 for t in trozos)):
                break  # leyenda o pie de la hoja: no es de ningún día
            huecos, con_texto = 0, True
            for t in trozos:
                primera, final = columnas.de(t.start()), columnas.de(t.end() - 1)
                destino = columnas.de((t.start() + t.end()) / 2)
                if final > primera and t.end() - t.start() > columnas.ancho * 1.15:
                    destino = primera
                    for c in range(primera, final + 1):
                        semana[c].ambigua = True
                semana[destino].lineas.append(t[0])
    if not columnas or not fila:
        raise PdfNoValido("No se reconoce un calendario mensual con las columnas L M X J V S D.")
    return [c for c in resultado if c.lineas]


def _normal(texto):
    return " ".join(str(texto).casefold().split())


def _numeros_de(texto):
    """Las cantidades que se pueden leer en un extracto, en sus unidades posibles (s, m)."""
    valores = set()
    for minutos, segundos in re.findall(r"(\d+)\s*[:'’]\s*(\d{2})", texto):
        valores.add(int(minutos) * 60 + int(segundos))
    for n in re.findall(r"\d+(?:[.,]\d+)?", texto):
        x = float(n.replace(",", "."))
        valores |= {x, x * 60, x * 1000, x * 3600}
        if re.fullmatch(r"\d{1,3}\.\d{3}", n):  # «1.000 m»
            valores.add(float(n.replace(".", "")))
    return valores


def _paso(crudo, casilla, avisos, evidencias):
    """Un paso ejecutable con respaldo literal en la casilla, o None."""
    extracto = str(crudo.get("evidencia") or "").strip()
    fin, valor = crudo.get("fin"), crudo.get("valor")
    if fin == "lap.button":
        valor = None
    if not extracto or _normal(extracto) not in casilla or (
            valor is not None and not any(abs(valor - v) < 0.5 for v in _numeros_de(extracto))):
        avisos.add("sin_respaldo")
        return None
    lento, rapido = crudo.get("ritmo_lento_s"), crudo.get("ritmo_rapido_s")
    ritmo = None
    if lento or rapido:
        lento, rapido = lento or rapido, rapido or lento
        if all(r in _numeros_de(casilla) for r in (lento, rapido)) and re.search(r"\d\s*[:'’]\s*\d{2}", casilla):
            ritmo = {"lento": max(lento, rapido), "rapido": min(lento, rapido)}
        else:
            avisos.add("sin_respaldo")
    evidencias.append({"campo": f"paso {len(evidencias) + 1}", "texto": extracto[:200]})
    return {"tipo": crudo.get("tipo"), "fin": fin, "valor": valor, "ritmo": ritmo}


def _pasos(crudos, casilla, avisos, evidencias):
    pasos = []
    for crudo in crudos[:MAXIMO_PASOS]:
        if crudo.get("tipo") != "repeat":
            paso = _paso(crudo, casilla, avisos, evidencias)
            if paso:
                pasos.append(paso)
            continue
        veces = crudo.get("repeticiones")
        dentro = [p for p in (_paso(c, casilla, avisos, evidencias) for c in crudo.get("pasos") or []) if p]
        if not isinstance(veces, int) or not re.search(rf"(?<!\d){veces}(?!\d)", casilla):
            avisos.add("sin_respaldo")
        elif dentro:
            pasos.append({"tipo": "repeat", "repeticiones": veces, "pasos": dentro})
    if len(crudos) > MAXIMO_PASOS:
        avisos.add("estructura_no_compatible")
    return pasos


def _sesion(cruda, casilla, posicion):
    avisos, evidencias = set(), []
    texto = _normal(casilla.texto)
    try:
        pasos = _pasos([p for p in cruda.get("pasos") or [] if isinstance(p, dict)], texto, avisos, evidencias)
        pasos = _PASOS.dump_python(_PASOS.validate_python(pasos), mode="json")
    except (ValidationError, TypeError, AttributeError):
        pasos = []
        avisos.add("estructura_no_compatible")
    deporte = "carrera" if cruda.get("deporte") == "carrera" else "otro"
    if deporte != "carrera":
        avisos.add("deporte_no_compatible")
    if cruda.get("estructura_compatible") is False:
        avisos.add("estructura_no_compatible")
    if not pasos:
        avisos.add("sin_pasos")
    if casilla.ambigua or cruda.get("ambiguo") or "�" in casilla.texto:
        avisos.add("texto_ambiguo")
    if not casilla.fecha or casilla.ambigua:
        avisos.add("fecha_ausente")
    return {
        "id": str(uuid.uuid4()), "posicion": posicion,
        "fecha": None if "fecha_ausente" in avisos else casilla.fecha.isoformat(),
        "deporte": deporte, "nombre": str(cruda.get("nombre") or "").strip()[:120].strip() or "Entrenamiento",
        "pasos": pasos, "evidencias": evidencias, "avisos": [a for a in AVISOS if a in avisos],
        "publicable": not avisos, "pagina_origen": casilla.pagina, "fila_calendario": casilla.fila,
        "columna_dia": LETRAS[casilla.columna],
    }


def presentar(sesion):
    """La sesión como la enseña la API: sin texto del PDF ni evidencias."""
    compatible = sesion["deporte"] == "carrera" and not set(sesion["avisos"]) & set(NO_COMPATIBLES)
    series = any(p["tipo"] == "repeat" for p in sesion["pasos"]) or "serie" in sesion["nombre"].casefold()
    return {"id": sesion["id"], "fecha": sesion["fecha"], "deporte": sesion["deporte"], "nombre": sesion["nombre"],
            "pasos": sesion["pasos"], "avisos": [AVISOS[a] for a in sesion["avisos"]],
            "publicable": sesion["publicable"], "compatible": compatible,
            "destacada": compatible and series and sesion["columna_dia"] == "X"}


def sesiones_de(paginas, ia):
    """Las sesiones de todas las casillas, ordenadas como aparecen. Las casillas iguales se preguntan una vez."""
    sesiones, respuestas, fallos = [], {}, 0
    for casilla in casillas(paginas):
        texto = casilla.texto
        if texto not in respuestas:
            try:
                respuestas[texto] = ia(texto)["sesiones"]
            except ollama_local.RespuestaNoValida:
                respuestas[texto] = None
        crudas = respuestas[texto]
        if crudas is None:
            fallos += 1
            crudas = [{"nombre": "Sin interpretar", "deporte": "carrera", "ambiguo": True, "pasos": []}]
        for cruda in crudas:
            if isinstance(cruda, dict) and len(sesiones) < MAXIMO_SESIONES:
                sesiones.append(_sesion(cruda, casilla, len(sesiones)))
    if not sesiones or fallos == len(sesiones):
        raise SinSesiones("No se ha podido sacar ninguna sesión del PDF.")
    return sesiones


class Importador:
    def __init__(self, repo, ia=ollama_local.interpretar):
        self.repo, self.ia = repo, ia

    def interpretar(self, datos):
        """Lee, interpreta y guarda la estructura. Nunca llama a Garmin."""
        self.repo.limpiar()
        sesiones = sesiones_de(extraer_paginas(datos), self.ia)
        importacion, expira = self.repo.guardar_importacion(sesiones)
        ordenadas = sorted(sesiones, key=lambda s: (s["fecha"] or "9999", s["posicion"]))
        return {"importacionId": importacion, "expiraEn": expira, "sesiones": [presentar(s) for s in ordenadas]}
