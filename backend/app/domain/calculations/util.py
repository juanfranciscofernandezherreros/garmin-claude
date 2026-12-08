"""Utilidades numéricas de los cálculos (spec 0089, T015c). Solo stdlib."""


def media(valores):
    """Media de los valores que no son None; None si no queda ninguno."""
    valores = [x for x in valores if x is not None]
    return sum(valores) / len(valores) if valores else None
