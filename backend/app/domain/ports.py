"""Puertos del dominio (spec 0089, T007). Interfaces que implementan repositorios e integraciones.

Regla: este módulo no importa FastAPI, pg8000, garminconnect, ui/ ni frontend/.
"""
from typing import Protocol


class RepositorioDatos(Protocol):
    def leer_dashboard(self, contexto): ...


class RepositorioPlan(Protocol):
    def leer(self, contexto): ...

    def guardar(self, contexto, plan, version_esperada): ...


class RepositorioNotas(Protocol):
    def listar(self, contexto): ...


class RepositorioComidas(Protocol):
    def listar(self, contexto): ...


class IntegracionGarmin(Protocol):
    def descargar(self, contexto, desde, hasta): ...


class RepositorioSnapshots(Protocol):
    def publicar(self, contexto, snapshot): ...
