"""Abre el dashboard en el ordenador y guarda las notas en Supabase (tabla garmin.notas, spec 0042).

Uso: python notas_local.py [--abrir] [--puerto N]
Solo escucha en 127.0.0.1 y solo sirve el dashboard y las notas: ningún otro fichero del proyecto.
La conexión sale de .env, como en el resto del programa; el navegador no recibe ninguna credencial.
"""
import argparse
import json
import re
import sys
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from plan_bd import PlanError, conectar

ROOT = Path(__file__).parent
DASHBOARD = ROOT / "dashboard.html"
PUERTO = 5182
MAXIMO = 2000
CAMPOS = "id, fecha, texto"


class Mala(Exception):
    def __init__(self, estado, mensaje):
        super().__init__(mensaje)
        self.estado = estado


def _nota(fila):
    return {"id": fila[0], "fecha": fila[1].isoformat(), "texto": fila[2]}


def _texto(datos):
    texto = datos.get("texto")
    if not isinstance(texto, str) or not 1 <= len(texto.strip()) <= MAXIMO:
        raise Mala(400, f"El texto debe tener entre 1 y {MAXIMO} caracteres.")
    return texto.strip()


def _fecha(datos):
    try:
        return date.fromisoformat(str(datos.get("fecha"))).isoformat()
    except ValueError:
        raise Mala(400, "La fecha no es válida.") from None


def operar(metodo, nota_id, datos):
    if metodo == "POST":
        parametros = {"f": _fecha(datos), "t": _texto(datos)}
    elif metodo == "PATCH":
        parametros = {"t": _texto(datos), "i": nota_id}
    con = conectar()
    try:
        if metodo == "GET":
            return [_nota(f) for f in con.run(f"SELECT {CAMPOS} FROM garmin.notas ORDER BY fecha DESC, id")]
        if metodo == "POST":
            filas = con.run("INSERT INTO garmin.notas (fecha, texto) VALUES (CAST(:f AS DATE), :t) "
                            f"RETURNING {CAMPOS}", **parametros)
        elif metodo == "PATCH":
            filas = con.run("UPDATE garmin.notas SET texto = :t, modificada = now() WHERE id = :i "
                            f"RETURNING {CAMPOS}", **parametros)
        else:
            filas = con.run(f"DELETE FROM garmin.notas WHERE id = :i RETURNING {CAMPOS}", i=nota_id)
        if not filas:
            raise Mala(404, "Esa nota ya no existe.")
        return [_nota(f) for f in filas]
    finally:
        con.close()


class Manejador(BaseHTTPRequestHandler):
    server_version = "NotasLocal"

    def log_message(self, *_):
        pass  # ni las direcciones ni el texto de las notas se escriben en ningún registro

    def _responder(self, estado, cuerpo, tipo="application/json; charset=utf-8"):
        if not isinstance(cuerpo, bytes):
            cuerpo = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _atender(self):
        metodo = self.command
        puerto = self.server.server_address[1]
        propios = {f"127.0.0.1:{puerto}", f"localhost:{puerto}"}
        # Otra web abierta en el navegador no puede usar este programa: se mira a quién va dirigida y de dónde viene
        origen = self.headers.get("Origin")
        if self.headers.get("Host") not in propios or (origen and origen.removeprefix("http://") not in propios):
            raise Mala(403, "Petición no permitida.")
        ruta = self.path.split("?")[0]
        if metodo == "GET" and ruta in ("/", "/dashboard.html"):
            if not DASHBOARD.exists():
                raise Mala(404, "No existe dashboard.html: genéralo primero.")
            return self._responder(200, DASHBOARD.read_bytes(), "text/html; charset=utf-8")
        m = re.fullmatch(r"/api/notas(?:/(\d{1,15}))?", ruta)
        if not m:
            raise Mala(404, "No existe.")
        # La cabecera propia obliga al navegador a pedir permiso antes si viene de otra web, y no se le da
        if self.headers.get("X-Notas") != "1":
            raise Mala(403, "Petición no permitida.")
        nota_id = int(m[1]) if m[1] else None
        if (metodo in ("PATCH", "DELETE")) != (nota_id is not None):
            raise Mala(405, "Operación no válida.")
        datos = {}
        if metodo in ("POST", "PATCH"):
            largo = int(self.headers.get("Content-Length") or 0)
            if not 0 < largo <= 20000:
                raise Mala(400, "Petición vacía o demasiado grande.")
            try:
                datos = json.loads(self.rfile.read(largo).decode("utf-8"))
                assert isinstance(datos, dict)
            except Exception:
                raise Mala(400, "Datos no válidos.") from None
        self._responder(200, operar(metodo, nota_id, datos))

    def _servir(self):
        try:
            self._atender()
        except Mala as e:
            self._responder(e.estado, {"error": str(e)})
        except PlanError as e:
            self._responder(503, {"error": f"Sin conexión con Supabase: {e}."})
        except Exception as e:  # el detalle puede llevar datos de la conexión: no se envía
            self._responder(500, {"error": f"No se ha podido completar ({type(e).__name__})."})

    do_GET = do_POST = do_PATCH = do_DELETE = _servir


class Servidor(ThreadingHTTPServer):
    allow_reuse_address = False  # en Windows, True dejaría abrir dos programas en el mismo puerto


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--abrir", action="store_true", help="abrir el dashboard en el navegador")
    ap.add_argument("--puerto", type=int, default=PUERTO)
    args = ap.parse_args()
    direccion = f"http://127.0.0.1:{args.puerto}/"
    try:
        servidor = Servidor(("127.0.0.1", args.puerto), Manejador)
    except OSError:
        if args.abrir:
            webbrowser.open(direccion)
        print(f"El puerto {args.puerto} ya está en uso: seguramente el dashboard ya está abierto en {direccion}")
        return 0
    print(f"Dashboard en {direccion}  (deja esta ventana abierta; ciérrala para terminar)", flush=True)
    if args.abrir:
        webbrowser.open(direccion)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
