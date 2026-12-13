"""La notación habitual de los calendarios de club (spec 0098), leída con reglas fijas: «10’ calentamiento», «Series: 6 x
1.000 m (rec 2’)», «Soltar 2’», «55’ rodaje suave». Devuelve lo mismo que la IA, con el texto que respalda cada paso.

Si una casilla tiene algo que estas reglas no entienden entero, no se adivina: se devuelve None y decide la IA.
"""
import re

_ENTRENO = re.compile(r"calentamiento|rodaje|series|soltar|fartlek|cuestas|trote|carrera continua", re.I)
_MINUTOS = r"(\d{1,3})\s*[’‘'′]"
_DISTANCIA = r"(\d{1,2}\.\d{3}|\d{2,5})(?:\s*m\b)?"
_REC = r"\(\s*rec\.?\s+([^)]*)\)"
_TERMINO = re.compile(rf"(\d{{1,2}})\s*x\s*(?:\(([^()]*)\)|{_DISTANCIA})\s*(?:{_REC})?\s*(?:bloque\s+(\S+))?", re.I)
_DURACION = re.compile(r"(\d{1,2}):(\d{2})\s*[’'′]?|(\d{1,3})\s*[’'′]")
_SUAVE = re.compile(r"\b(rodaje|regenerativo|controlado|suave|cómodo|en|trabajo|forzado|sostenible)\b", re.I)


def es_entrenamiento(lineas):
    return bool(_ENTRENO.search(" ".join(lineas)))


def nombre_de_otra(lineas):
    """Para lo que no es de correr por tu cuenta (carreras, fuerza, citas): su texto, o nada si es descanso."""
    texto = " ".join(lineas).strip()
    return "" if re.fullmatch(r"(?:descanso\s*)+", texto, re.I) else texto


def _apartados(lineas):
    """Cada apartado empieza en «-»; las líneas que no, continúan el anterior. Las notas («*») no cuentan."""
    apartados = []
    for linea in lineas:
        linea = linea.strip()
        if linea.startswith("*"):
            continue
        if linea.startswith("-") or not apartados:
            apartados.append(linea)
        else:
            apartados[-1] += " " + linea
    return apartados


def _segundos(texto):
    """Las duraciones escritas en un descanso: «2’», «1:45», «2’ y 1:45»."""
    halladas = list(_DURACION.finditer(texto))
    if re.sub(r"[\sy,]+", "", _DURACION.sub("", texto)):
        return None
    return [int(m[1]) * 60 + int(m[2]) if m[1] else int(m[3]) * 60 for m in halladas]


def _paso(tipo, fin, valor, evidencia):
    return {"tipo": tipo, "fin": fin, "valor": valor, "evidencia": evidencia}


def _metros(texto):
    return int(texto.replace(".", ""))


def _series(cuerpo, evidencia):
    """(pasos, resumen, dudoso) de «1 x 1.500 (rec 2:30) + 3 x (1.000 + 500) (rec 2’ y 1:45) Bloque 2:30»."""
    pasos, resumen, dudoso, resto = [], [], False, cuerpo
    for m in _TERMINO.finditer(cuerpo):
        veces, grupo, distancia, rec, bloque = m.groups()
        resto = resto.replace(m[0], " ", 1)
        descansos = _segundos(rec) if rec else []
        if descansos is None:
            return None
        if grupo is None:
            if len(descansos) > 1:
                return None
            distancias = [_metros(distancia)]
        else:
            partes = [re.fullmatch(_DISTANCIA, d.strip(), re.I) for d in grupo.split("+")]
            if not all(partes):
                return None
            distancias = [_metros(p[1]) for p in partes]
        if len(descansos) == 1 and not bloque:  # un solo descanso vale detrás de cada distancia
            descansos = descansos * len(distancias)
        if bloque:  # el descanso entre bloques va detrás de la última distancia
            entre = _segundos(bloque.rstrip("."))
            if not entre or len(descansos) >= len(distancias):
                return None
            faltan = len(distancias) - 1 - len(descansos)
            descansos, dudoso = [*descansos, *descansos[-1:] * faltan, *entre], True
        dentro = []
        for i, metros in enumerate(distancias):
            dentro.append(_paso("interval", "distance", metros, evidencia))
            if i < len(descansos):
                dentro.append(_paso("recovery", "time", descansos[i], evidencia))
        veces = int(veces)
        if veces > 1:
            pasos.append({"tipo": "repeat", "repeticiones": veces, "pasos": dentro, "evidencia": evidencia})
        else:
            pasos.extend(dentro)
        texto = " + ".join(str(d) for d in distancias)
        resumen.append(f"{veces} x ({texto})" if grupo else f"{veces} x {texto}")
    if not pasos or re.sub(r"[\s+.]+", "", resto):
        return None
    return pasos, " + ".join(resumen), dudoso


def interpretar(lineas):
    """{"sesiones": [una]} si se entiende la casilla entera; si no, None."""
    pasos, nombre, dudoso = [], "", False
    for apartado in _apartados(lineas):
        evidencia = apartado
        texto = apartado.lstrip("- ").strip().rstrip(".").strip()
        bajo = texto.lower()
        if re.fullmatch(r"estiramientos", bajo):
            continue
        if re.fullmatch(r"calentamiento(?: y tc)?(?: y estiramientos)?", bajo):
            pasos.append(_paso("warmup", "lap.button", None, evidencia))
        elif m := re.fullmatch(rf"{_MINUTOS}\s*(?:de )?calentamiento(?: y tc)?", bajo):
            pasos.append(_paso("warmup", "time", int(m[1]) * 60, evidencia))
        elif m := re.fullmatch(rf"(?:{_MINUTOS}\s*(?:de )?soltar|soltar\s*{_MINUTOS})(?: y estiramientos)?", bajo):
            pasos.append(_paso("cooldown", "time", int(m[1] or m[2]) * 60, evidencia))
        elif bajo.startswith("series"):
            series = _series(re.sub(r"^series\s*:?", "", texto, flags=re.I).strip(), evidencia)
            if not series:
                return None
            pasos.extend(series[0])
            nombre, dudoso = f"Series {series[1]}", dudoso or series[2]
        elif "rodaje" in bajo:
            sin_cadencia = re.sub(rf"(subiendo\s+)?cada\s+{_MINUTOS}(\s+de\s+ritmo)?", " ", bajo)
            minutos = [int(x) for x in re.findall(_MINUTOS, sin_cadencia)]
            sobra = _SUAVE.sub(" ", re.sub(_MINUTOS, " ", sin_cadencia))
            if not minutos or re.sub(r"[\s+.,]+", "", sobra):
                return None
            pasos.extend(_paso("interval", "time", x * 60, evidencia) for x in minutos)
            nombre = nombre or f"Rodaje {sum(minutos)} min"
        else:
            return None
    if not any(p["tipo"] in ("interval", "repeat") for p in pasos):
        return None
    return {"sesiones": [{"nombre": nombre or "Entrenamiento", "deporte": "carrera", "estructura_compatible": True,
                          "ambiguo": dudoso, "pasos": pasos}]}
