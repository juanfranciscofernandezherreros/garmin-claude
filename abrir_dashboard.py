"""Abre el dashboard: API y web de React en este ordenador (specs 0089, 0091 y 0108). Deja la ventana abierta mientras
lo uses. Doble clic o: python abrir_dashboard.py"""
import sys

import lanzador

if __name__ == "__main__":
    lanzador.asegurar_venv(__file__)
    lanzador.titulo("Dashboard Garmin (no cerrar mientras lo uses)")
    codigo = lanzador.ejecutar("servidor_local", "--abrir")
    if codigo:
        lanzador.pausar()
    sys.exit(codigo)
