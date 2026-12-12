"""Duplicidades reales entre dos respuestas JSON (spec 0096, P18-A y P18-B): subárboles idénticos en las dos.

Coincidir en contenido no es duplicar: un valor pequeño (un 0, una fecha) coincide por azar. Solo se cuentan los
subárboles de al menos `minimo` bytes serializados y sin contar dos veces los que están dentro de otro ya contado.
Se informa de la ruta en cada respuesta, para decidir con el esquema y el propósito si es una duplicidad semántica.
"""
import json


def _tamano(valor):
    return len(json.dumps(valor, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def _recorrer(valor, ruta, minimo, salida):
    if isinstance(valor, (dict, list)) and valor:
        t = _tamano(valor)
        if t >= minimo:
            salida.append((ruta, t, json.dumps(valor, ensure_ascii=False, sort_keys=True)))
        hijos = valor.items() if isinstance(valor, dict) else enumerate(valor)
        for k, v in hijos:
            _recorrer(v, f"{ruta}/{k}", minimo, salida)


def subarboles(documento, minimo=200):
    salida = []
    _recorrer(documento, "", minimo, salida)
    return salida


def comparar(a, b, minimo=200):
    """{bytes_a, bytes_b, redundantes, coincidencias:[{ruta_a, ruta_b, bytes}]}. `redundantes`: bytes de `b` que ya
    están (idénticos) en `a`, sin contar subárboles anidados dos veces."""
    en_a = {}
    for ruta, t, huella in subarboles(a, minimo):
        en_a.setdefault(huella, (ruta, t))
    coincidencias, cubiertas = [], []
    for ruta, t, huella in sorted(subarboles(b, minimo), key=lambda x: (x[0].count("/"), x[0])):
        if huella in en_a and not any(ruta == c or ruta.startswith(c + "/") for c in cubiertas):
            coincidencias.append({"ruta_a": en_a[huella][0], "ruta_b": ruta, "bytes": t})
            cubiertas.append(ruta)
    return {"bytes_a": _tamano(a), "bytes_b": _tamano(b), "redundantes": sum(c["bytes"] for c in coincidencias),
            "coincidencias": coincidencias}
