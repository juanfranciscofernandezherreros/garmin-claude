"""Doble clic: sincroniza Garmin Connect con la base y baja los detalles de las actividades nuevas (specs 0095 y 0108).

Solo sincroniza: no genera ni compila nada, y nunca usa --borrar-eliminadas. Necesita la base encendida. Si un paso
falla, se para, lo dice y espera una tecla. Sin ventana: sincronizar.py. Para ver los datos: abrir_dashboard.py."""
import sys
import time

import lanzador

PASOS = (("garmin_sync", "Sincronizando con Garmin Connect..."),
         ("garmin_details", "Descargando detalles de actividades nuevas..."))

if __name__ == "__main__":
    lanzador.asegurar_venv(__file__)
    lanzador.titulo("Sincronizando Garmin")
    for numero, (orden, texto) in enumerate(PASOS, 1):
        print(f"\n[{numero}/{len(PASOS)}] {texto}", flush=True)
        if lanzador.ejecutar(orden):
            print("\n*** Algo ha fallado (mira el mensaje de arriba y sync.log). ***")
            lanzador.pausar()
            sys.exit(1)
    print("\nListo. Para ver los datos, abre «abrir_dashboard.py».")
    if sys.stdin and sys.stdin.isatty():
        time.sleep(5)
