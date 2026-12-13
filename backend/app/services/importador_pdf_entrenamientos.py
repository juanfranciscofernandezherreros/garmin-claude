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
from app.services import notacion_entrenamientos as notacion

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
    "deporte_sin_respaldo": "La IA cree que no es de carrera, pero el PDF no lo dice: compruébalo.",
    "texto_demasiado_largo": "La casilla es demasiado larga para leerla entera: no se puede crear.",
    "estructura_no_compatible": "La estructura de esta sesión no se puede representar: no se puede crear.",
}
NO_COMPATIBLES = ("deporte_no_compatible", "estructura_no_compatible", "texto_demasiado_largo")
OTRO_DEPORTE = re.compile(r"\b(bici|bicicleta|ciclismo|spinning|natacion|nadar|piscina|eliptica|fuerza|gimnasio)\b", re.I)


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
        return "\n".join(self.lineas)

    @property
    def demasiado_larga(self):
        return len(self.texto) > MAXIMO_TEXTO_CASILLA


@dataclass(frozen=True)
class Palabra:
    """Una palabra de la hoja: de dónde a dónde va, su línea base y su letra."""
    x0: float
    x1: float
    y: float
    alto: float
    texto: str


def _palabras(pagina, lector):
    """Las palabras con su posición real. Usa el analizador de disposición de pypdf (versión fijada)."""
    from pypdf.generic import ContentStream
    from pypdf._text_extraction._layout_mode import _fixed_width_page as disposicion
    contenido = pagina.get("/Contents")
    if contenido is None:
        return []
    fuentes = pagina._layout_mode_fonts()
    ordenes = iter(ContentStream(contenido.get_object(), lector, "bytes").operations)
    estado, trozos = disposicion.TextStateManager(), []
    for operandos, orden in ordenes:
        if orden in (b"BT", b"q"):
            _, nuevos = disposicion.recurse_to_target_op(
                ordenes, estado, b"ET" if orden == b"BT" else b"Q", fuentes, False)
            trozos.extend(nuevos)
        elif orden == b"Tf":
            disposicion.set_font_operation(estado, fuentes, operandos)
        else:
            estado.set_state_param(orden, operandos)

    letras, inclinadas, anterior = [], [], False
    for trozo in trozos:
        if not trozo.text:
            continue
        inclinada = abs(trozo.transform[1]) > 0.01
        if inclinada:  # un rótulo en diagonal («Navidad») es una sola palabra donde empieza
            if anterior and abs(trozo.tx - inclinadas[-1][1]) < trozo.font_height and abs(
                    trozo.ty - inclinadas[-1][5]) < trozo.font_height * 1.5:
                inclinadas[-1][1:2] = [trozo.displaced_tx]
                inclinadas[-1][4] += trozo.text
                inclinadas[-1][5] = trozo.ty
            else:
                inclinadas.append([trozo.tx, trozo.displaced_tx, trozo.ty, trozo.font_height, trozo.text, trozo.ty])
        else:
            paso = (trozo.displaced_tx - trozo.tx) / len(trozo.text)
            letras.extend(Palabra(trozo.tx + i * paso, trozo.tx + (i + 1) * paso, trozo.ty, trozo.font_height, c)
                          for i, c in enumerate(trozo.text))
        anterior = inclinada

    palabras = [Palabra(*datos[:5]) for datos in inclinadas]
    for linea in _lineas(letras):
        actual = None
        for letra in linea:
            if actual and (letra.texto.isspace() or letra.x0 - actual.x1 > letra.alto * 0.18):
                palabras.append(actual)
                actual = None
            if letra.texto.isspace():
                continue
            actual = letra if not actual else Palabra(actual.x0, letra.x1, actual.y, actual.alto,
                                                       actual.texto + letra.texto)
        if actual:
            palabras.append(actual)
    return palabras


def _lineas(palabras):
    """Las palabras agrupadas por línea base, de arriba abajo y de izquierda a derecha."""
    lineas = []
    for p in sorted(palabras, key=lambda p: -p.y):
        if lineas and abs(lineas[-1][0].y - p.y) <= 2:
            lineas[-1].append(p)
        else:
            lineas.append([p])
    return [sorted(linea, key=lambda p: p.x0) for linea in lineas]


def extraer_paginas(datos):
    """Las palabras de cada página, con su posición."""
    from pypdf import PdfReader
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)  # sus avisos pueden repetir contenido del documento
    if not datos.startswith(b"%PDF-"):
        raise PdfNoValido("El fichero no es un PDF.")
    try:
        lector = PdfReader(io.BytesIO(datos))
        if lector.is_encrypted:
            raise PdfNoValido("El PDF está protegido con contraseña.")
        paginas = [_palabras(p, lector) for p in lector.pages]
    except PdfNoValido:
        raise
    except Exception:  # noqa: BLE001 — un PDF dañado puede fallar de muchas formas; el detalle no se cuenta
        raise PdfNoValido("El PDF está dañado o no se puede leer.") from None
    if not any(paginas):
        raise PdfNoValido("El PDF no tiene texto legible (¿está escaneado?).")
    return paginas


def _sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def _cabecera(linea):
    """Los centros de las siete columnas si la línea es la cabecera de días."""
    for i in range(len(linea) - 6):
        siete = tuple(_sin_acentos(p.texto).upper() for p in linea[i:i + 7])
        if siete in (LETRAS, NOMBRES_DIA):
            return [(p.x0 + p.x1) / 2 for p in linea[i:i + 7]]
    return None


def _numeros(linea):
    """True si la línea es la fila de números de una semana."""
    return 3 <= len(linea) <= 7 and all(p.texto.isdigit() and 1 <= int(p.texto) <= 31 for p in linea)


class _Columnas:
    """Los bordes de las siete columnas. Con el número centrado, a medio camino entre las letras de la cabecera; con
    el número en la esquina derecha (columnas de anchos distintos), el borde es donde acaba cada número."""

    def __init__(self, centros, filas):
        completas = [f for f in filas if len(f) == 7]
        derechas = [max(f[i].x1 for f in completas) for i in range(7)] if completas else []
        alto = completas[0][0].alto if completas else 0
        if derechas and all(d - c > alto * 1.5 for d, c in zip(derechas, centros)):
            margen = alto * 0.4
            self.bordes = [2 * centros[0] - derechas[0] - margen, *(d + margen for d in derechas)]
        else:
            ancho = (centros[-1] - centros[0]) / 6
            medios = [(a + b) / 2 for a, b in zip(centros, centros[1:])]
            self.bordes = [centros[0] - ancho / 2, *medios, centros[-1] + ancho / 2]

    def de(self, posicion):
        for i in range(7):
            if posicion < self.bordes[i + 1]:
                return i
        return 6

    def ancho(self, i):
        return self.bordes[i + 1] - self.bordes[i]


def _mes_y_anio(lineas):
    texto = _sin_acentos(" ".join(p.texto for linea in lineas for p in linea)).lower()
    meses = {m for m in MESES if re.search(rf"\b{m}\b", texto)}
    anios = set(re.findall(r"\b(20\d\d)\b", texto))
    return (MESES.index(meses.pop()) + 1 if len(meses) == 1 else None,
            int(anios.pop()) if len(anios) == 1 else None)


def _segmentos(linea):
    """Las palabras seguidas (separadas por un espacio normal) de una línea."""
    segmentos = []
    for p in linea:
        if segmentos and p.x0 - segmentos[-1][-1].x1 <= p.alto * 0.7:
            segmentos[-1].append(p)
        else:
            segmentos.append([p])
    return segmentos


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
    resultado, centros, mes, anio, lunes, fila = [], None, None, None, None, 0
    for numero, pagina in enumerate(paginas, 1):
        lineas = _lineas(pagina)
        inicio = 0
        for i, linea in enumerate(lineas):
            encontrados = _cabecera(linea)
            if encontrados:
                centros, inicio = encontrados, i + 1
                m, a = _mes_y_anio(lineas[:i])
                mes, anio = m or mes, a or anio
                break
        filas = [i for i in range(inicio, len(lineas)) if _numeros(lineas[i])]
        if not centros or not filas:
            continue
        columnas = _Columnas(centros, [lineas[i] for i in filas])
        alturas = [lineas[i][0].y for i in filas]
        suelo = alturas[-1] - min(a - b for a, b in zip(alturas, alturas[1:])) if len(filas) > 1 else None
        semana = {}
        for i in range(filas[0], len(lineas)):
            linea = lineas[i]
            if i in filas:
                dias = {columnas.de((p.x0 + p.x1) / 2): int(p.texto) for p in linea}
                lunes = _lunes(dias, mes, anio, lunes, fila == 0) if len(dias) == len(linea) else None
                fila += 1
                semana = {c: Casilla(numero, fila, c, lunes + timedelta(days=c) if lunes else None) for c in range(7)}
                resultado.extend(semana.values())
                continue
            if i > filas[-1] and ((suelo is not None and linea[0].y <= suelo) or FIN_CALENDARIO.match(linea[0].texto)):
                break  # leyenda o pie de la hoja: no es de ningún día
            textos = {}
            for segmento in _segmentos(linea):
                x0, x1 = segmento[0].x0, segmento[-1].x1
                primera, final = columnas.de(x0), columnas.de(x1)
                destino = columnas.de((x0 + x1) / 2)
                if final > primera and x1 - x0 > columnas.ancho(primera) * 1.15:
                    destino = primera
                    for c in range(primera, final + 1):
                        semana[c].ambigua = True
                textos.setdefault(destino, []).extend(p.texto for p in segmento)
            for c, palabras in textos.items():
                semana[c].lineas.append(" ".join(palabras))
    if not centros or not fila:
        raise PdfNoValido("No se reconoce un calendario mensual con las columnas L M X J V S D.")
    return [c for c in resultado if c.lineas]


def _normal(texto):
    texto = str(texto).translate(dict.fromkeys((0x2019, 0x2018, 0x2032, 0x60, 0xB4), "'"))  # el modelo cambia las comillas al copiar
    return " ".join(texto.casefold().split())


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
    otro_deporte = OTRO_DEPORTE.search(_sin_acentos(casilla.texto))
    deporte = "carrera" if cruda.get("deporte") == "carrera" and not otro_deporte else "otro"
    nombre = str(cruda.get("nombre") or "").strip()
    if cruda.get("de_la_ia"):  # ni el nombre ni el deporte se dan por buenos si el PDF no los dice
        if _normal(nombre) not in texto:
            nombre = casilla.lineas[0].lstrip("-* ").strip()
        if deporte == "otro" and not otro_deporte:
            avisos.add("deporte_sin_respaldo")
    if casilla.demasiado_larga:
        avisos.add("texto_demasiado_largo")
    if deporte != "carrera":
        avisos.add("deporte_no_compatible")
    if cruda.get("estructura_compatible") is False:
        avisos.add("estructura_no_compatible")
    if not pasos and deporte == "carrera":
        avisos.add("sin_pasos")
    if casilla.ambigua or cruda.get("ambiguo") or "�" in casilla.texto:
        avisos.add("texto_ambiguo")
    if not casilla.fecha or casilla.ambigua:
        avisos.add("fecha_ausente")
    return {
        "id": str(uuid.uuid4()), "posicion": posicion,
        "fecha": None if "fecha_ausente" in avisos else casilla.fecha.isoformat(),
        "deporte": deporte, "nombre": nombre[:120].strip() or "Entrenamiento",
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


def _leer_casilla(lineas, texto, ia):
    """Las sesiones de una casilla, o None si nadie la entiende. Lo que no es de correr no llega a la IA."""
    if not notacion.es_entrenamiento(lineas):
        nombre = notacion.nombre_de_otra(lineas)
        return [{"nombre": nombre, "deporte": "otro", "pasos": []}] if nombre else []
    conocida = notacion.interpretar(lineas)
    if conocida:
        return conocida["sesiones"]
    if len(texto) > MAXIMO_TEXTO_CASILLA:  # a medias no se interpreta
        return None
    try:
        return [{**c, "de_la_ia": True} for c in ia(texto)["sesiones"] if isinstance(c, dict)]
    except ollama_local.RespuestaNoValida:
        return None


def sesiones_de(paginas, ia):
    """Las sesiones de todas las casillas, ordenadas como aparecen. Las casillas iguales se preguntan una vez."""
    sesiones, respuestas, fallos = [], {}, 0
    for casilla in casillas(paginas):
        texto = casilla.texto
        if texto not in respuestas:
            respuestas[texto] = _leer_casilla(casilla.lineas, texto, ia)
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
