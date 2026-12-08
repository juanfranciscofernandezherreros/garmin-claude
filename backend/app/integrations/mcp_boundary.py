"""Frontera para una futura integración MCP (spec 0089, T044; FR-018). No hay ninguna herramienta MCP.

Un adaptador MCP, cuando tenga su propia spec, entrará por aquí y recibirá los casos de uso ya montados: no importará
repositorios, routers ni el frontend. Solo se ofrecen lecturas; una operación que escriba, sincronice o borre
necesita su propia aprobación. Nada del proyecto importa todavía este módulo.
"""
from typing import Protocol


class PuertoMCP(Protocol):
    """Lo que una integración MCP puede pedir. Las mismas respuestas que GET /api/v1/dashboard y /plan."""

    def dashboard(self):
        """La respuesta del dashboard (DashboardResponse)."""
        ...

    def plan(self):
        """El plan con su versión: {"version": …, "plan": …}."""
        ...
