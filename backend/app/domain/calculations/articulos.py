"""Pestaña Artículos (spec 0089, T015). Traslado de ui/articulos.js: los bloques «fechas» se resuelven contra el
calendario del plan. Sin cambios de lógica. Solo stdlib. Equivalencia probada con casos_articulos.json."""
import re


def articulos(lista):
    """Del más reciente al más antiguo; a igual fecha, en el orden del plan (el sort es estable)."""
    return sorted(lista or [], key=lambda a: a["fecha"], reverse=True)


def dias_que_encajan(buscar, desde, M):
    """Días del calendario cuyo título encaja con «buscar» (sin distinguir mayúsculas), desde una fecha si la hay."""
    re_b = re.compile(buscar, re.IGNORECASE)
    return [{"fecha": k, "label": M[k]["label"]} for k in sorted(M)
            if (not desde or k >= desde) and re_b.search(M[k]["label"])]


def articulo_vista(lista, id, M):
    """El artículo con los bloques «fechas» resueltos; None si no existe."""
    a = next((x for x in (lista or []) if x["id"] == id), None)
    if a is None:
        return None
    bloques = [{**b, "dias": dias_que_encajan(b["buscar"], b.get("desde"), M)} if b.get("tipo") == "fechas" else b
               for b in a["bloques"]]
    return {**a, "bloques": bloques}
