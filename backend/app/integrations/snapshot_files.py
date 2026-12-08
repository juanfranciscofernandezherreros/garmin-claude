"""Escribe las instantáneas en los ficheros de las apps (spec 0089, T034). Todos están fuera de git."""
import json


def _texto(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def escribir_app(datos, ruta):
    """datos.json de la app nativa."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(_texto(datos), encoding="utf-8")


def escribir_reloj(ficheros, carpeta, maximo):
    """Los JSON del reloj; avisa del que pase de `maximo` bytes."""
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, contenido in ficheros.items():
        t = _texto(contenido)
        (carpeta / nombre).write_text(t, encoding="utf-8")
        if len(t.encode("utf-8")) > maximo:
            print(f"Aviso: {nombre} ocupa {len(t.encode('utf-8'))} bytes; puede no caber en la memoria del reloj")
