"""Base común de los esquemas (spec 0089, T009). Entradas estrictas: campos desconocidos dan 422."""
from pydantic import BaseModel, ConfigDict


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Salida(BaseModel):
    model_config = ConfigDict(extra="forbid")
