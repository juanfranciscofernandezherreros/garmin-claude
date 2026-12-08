"""Pestaña Resumen (spec 0089, T015). Traslado de ui/resumen.js: barras del volumen semanal.
Sin cambios de lógica. Solo stdlib. Equivalencia probada con casos_articulos.json."""


def vol_barras(vol):
    """Barras del volumen semanal. vol = [[lunes, real km o None, plan km o None], …].

    La semana en curso (la última con real) se pinta con el plan en gris claro hasta que lo hecho lo supere.
    tipo: «real» (lo hecho), «plan» (semana futura) o «curso» (semana en curso, aún por debajo del plan).
    """
    ci = next((i for i, v in enumerate(vol) if v[1] is None), len(vol)) - 1

    def usa_plan(v, i):
        return v[1] is None or (i == ci and v[2] is not None and v[1] < v[2])

    out = []
    for i, v in enumerate(vol):
        usa = usa_plan(v, i)
        valor = (v[2] if v[2] is not None else 0) if usa else v[1]
        tipo = "curso" if (i == ci and usa) else ("real" if v[1] is not None else "plan")
        out.append({"lunes": v[0], "real": v[1], "plan": v[2], "valor": valor, "tipo": tipo})
    return out
