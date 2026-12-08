"""Sirve el dashboard al día en el ordenador (spec 0049) y guarda las notas en la base de .env (Supabase o local, spec 0088; garmin.notas, spec 0042).

Uso: python notas_local.py [--abrir] [--puerto N]
Solo escucha en 127.0.0.1 y solo sirve el dashboard, api/datos, las notas, la sincronización con Garmin
(api/sincronizar, spec 0058) y la documentación de la API (api/docs y api/openapi.json, spec 0050):
ningún otro fichero del proyecto.
Cada vez que se abre la página, mira si algo ha cambiado en Supabase; si no, usa lo que ya tiene en memoria.
Con ?fresco=1 vuelve a leerlo todo.
La conexión sale de .env, como en el resto del programa; el navegador no recibe ninguna credencial.

Frontend y backend separados (spec 0089): con la variable de entorno GARMIN_LEGACY_DASHBOARD=0 no atiende nada él;
arranca la API (127.0.0.1:5182) y el frontend (127.0.0.1:5180) y cierra los dos al terminar. Sin la variable, o con 1,
funciona como siempre. El camino nuevo no será el de siempre hasta que sepa sincronizar (T028).
"""
import argparse
import contextlib
import html as _html
import io
import os
import subprocess
import threading
import time
import json
import re
import secrets
import socket
import sys
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import build_dashboard
import serve
from datos_dashboard import ErrorDatos, construir
from frontend import ensamblar
from app.services.sync_launcher import motivo  # noqa: E402  (spec 0089: backend/ ya está en la ruta)
from plan_bd import PlanError, conectar, usuario_actual

ROOT = Path(__file__).parent
PUERTO = 5182
PUERTO_WEB = 5180  # frontend separado (spec 0089)
MAXIMO = 2000
# El navegador ha cortado mientras se le contestaba (recargar, cambiar de página): no hay a quién responder (spec 0075)
CORTADA = (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)
CAMPOS = "id, fecha, texto"
CAMPOS_COMIDA = "id, fecha, momento, texto"


# Documentación de la API (spec 0050): rutas fijas, nunca un nombre sacado de la petición
VENDOR = ROOT / "ui" / "vendor" / "swagger-ui"
FICHEROS_DOCS = {
    "/api/openapi.json": (ROOT / "docs" / "openapi.json", "application/json; charset=utf-8"),
    "/api/docs/swagger-ui-bundle.js": (VENDOR / "swagger-ui-bundle.js", "text/javascript; charset=utf-8"),
    "/api/docs/swagger-ui.css": (VENDOR / "swagger-ui.css", "text/css; charset=utf-8"),
}
# Lo que atiende el programa; comprobar.py docs exige que docs/openapi.json describa exactamente esto
RUTAS = {
    "/": {"get"}, "/dashboard.html": {"get"}, "/api/datos": {"get"},
    "/api/notas": {"get", "post"}, "/api/notas/{id}": {"patch", "delete"}, "/api/sincronizar": {"post"},
    "/api/comidas": {"get", "post"}, "/api/comidas/{id}": {"patch", "delete"},
    "/api/docs": {"get"}, **{r: {"get"} for r in FICHEROS_DOCS},
}
PAGINA_DOCS = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>API local del dashboard</title>
<link rel="stylesheet" href="/api/docs/swagger-ui.css">
<style>
:root{color-scheme:light}
body{margin:0;background:#fff;overflow-x:hidden}
.aviso{font:14px system-ui,sans-serif;margin:0;padding:10px 16px;background:#fff4d6;color:#5c4400;border-bottom:1px solid #e6cf8a}
.swagger-ui .wrapper{padding:0 16px;box-sizing:border-box;max-width:100%}
.swagger-ui .opblock .opblock-summary{flex-wrap:wrap}
.swagger-ui .opblock .opblock-summary-path{word-break:break-all}
.swagger-ui table{display:block;overflow-x:auto}
.swagger-ui .highlight-code,.swagger-ui pre{max-width:100%;overflow-x:auto}
</style></head><body>
<p class="aviso">Las pruebas trabajan sobre tus notas reales. Para probar, crea una nota y bórrala después.</p>
<div id="swagger-ui"></div>
<script src="/api/docs/swagger-ui-bundle.js"></script>
<script>
SwaggerUIBundle({
  url: "/api/openapi.json", dom_id: "#swagger-ui", validatorUrl: null, deepLinking: true,
  requestInterceptor: function (r) { r.headers["X-Notas"] = "1"; return r; }
});
</script></body></html>""".encode("utf-8")


# Lo último leído de Supabase y la «huella» de las tablas cuando se leyó. «version» es una marca al azar de esa
# lectura (no sale de los datos) y «vistas», lo calculado con ella: se calcula una sola vez (spec 0090)
_cache = {"huella": None, "datos": None, "html": None, "version": None, "vistas": None}
_cerrojo = threading.Lock()
TABLAS = ("plan", "actividades", "diario", "pesos", "metricas")


def huella():
    """Algo que cambia cuando cambia cualquier dato del dashboard: filas y última modificación de cada tabla, y el día."""
    partes = ", ".join(f"(SELECT count(*)::text || '/' || coalesce(max(actualizado)::text, '') FROM garmin.{t} WHERE user_id = :u)"
                       for t in TABLAS)
    partes += ", (SELECT max(fecha)::text FROM garmin.cargas WHERE user_id = :u)"
    con = conectar()
    try:
        usuario = usuario_actual(con)
        return (date.today().isoformat(), usuario, *con.run(f"SELECT {partes}", u=usuario)[0])
    finally:
        con.close()


def huella_codigo():
    """Qué versión de los ficheros del programa hay en el disco (spec 0063)."""
    ficheros = sorted([*ROOT.glob("*.py"), *(p for p in (ROOT / "ui").glob("*") if p.is_file()),
                       *(p for p in (ROOT / "frontend" / "src").rglob("*") if p.is_file()),
                       *(ROOT / "backend" / "app").rglob("*.py")])
    return tuple((p.name, p.stat().st_mtime_ns) for p in ficheros)


CODIGO_AL_ARRANCAR = huella_codigo()
AVISO_CODIGO = ('<div role="alert" style="position:fixed;left:12px;right:92px;bottom:12px;z-index:99;padding:10px 14px;'
                'border-radius:10px;background:#7c2d12;color:#fff;font:600 14px system-ui,sans-serif">'
                'El programa del dashboard se ha actualizado: cierra su ventana y vuelve a abrir '
                '«Abrir dashboard.bat».</div>').encode("utf-8")


def con_aviso_de_codigo(html):
    if huella_codigo() == CODIGO_AL_ARRANCAR:
        return html
    antes, cierre, despues = html.rpartition(b"</body>")
    return antes + AVISO_CODIGO + cierre + despues


# Solo se inyecta en la web servida por la API local, nunca en los HTML de las apps.
ACTUALIZACION_WEB = b"""<script>
(()=>{
 const pintar=setTab;
 let ultima=st.tab, solicitud=0, marca='';
 const aviso=document.createElement('div');
 aviso.setAttribute('role','status');
 aviso.className='sm';
 aviso.hidden=true;
 document.querySelector('header').after(aviso);
 // marca: version de los datos que la pagina ya tiene aplicados; con 304 no llega nada y se pinta con ellos
 async function leer(todo){
  const turno=++solicitud;
  aviso.hidden=false;aviso.textContent='Consultando datos...';
  try{
   const cabeceras={'X-Notas':'1'};
   if(marca&&!todo)cabeceras['If-None-Match']=marca;
   const r=await fetch(todo?'api/datos?fresco=1':'api/datos',{headers:cabeceras,cache:'no-store'});
   if(r.status!==304){
    if(!r.ok)throw Error('HTTP '+r.status);
    const d=await r.json();
    if(turno!==solicitud)return;
    if(!Array.isArray(d.D)||!d.PL||!d.X||!d.V)throw Error('Formato de datos incorrecto');
    D=d.D;X=d.X;PL=d.PL;ponerVistas(d.V);
    marca=r.headers.get('ETag')||'';
   }
   if(turno!==solicitud)return;
   // tambien sin datos nuevos: pueden haber llegado estando en otra pestana
   if(st.tab==='ls')renderChips();
   pintar();
   aviso.hidden=true;
  }catch(e){
   if(turno!==solicitud)return;
   pintar();
   aviso.textContent='No se han podido consultar los datos. Se muestran los ultimos disponibles. ';
   const b=document.createElement('button');b.type='button';b.textContent='Reintentar';b.onclick=()=>leer();aviso.append(b);
  }
 }
 setTab=function(){
  if(st.tab===ultima){pintar();return}
  ultima=st.tab;
  leer();
 };
 const recarga=document.querySelector('#recarga');
 if(recarga)recarga.addEventListener('click',e=>{e.preventDefault();leer(true)});
 leer();
})();
</script>"""


def con_actualizacion_web(html):
    return html.replace(b"</body>", ACTUALIZACION_WEB + b"</body>", 1)


def datos_actuales(fresco=False, solo_datos=False):
    """La API devuelve datos; el HTML solo se prepara al solicitar una pagina."""
    with _cerrojo:
        h = huella()
        if fresco or h != _cache["huella"] or _cache["datos"] is None:
            with contextlib.redirect_stdout(io.StringIO()):
                datos = construir()
            _cache.update(huella=h, datos=datos, html=None, version=secrets.token_hex(8), vistas=None)
        if not solo_datos and _cache["html"] is None:
            _cache["html"] = build_dashboard.pagina(_cache["datos"]).encode("utf-8")
        return _cache["datos"], _cache["html"]


def respuesta_datos(fresco=False, conocida=None):
    """(marca, datos con sus vistas) o (marca, None) si la página ya tiene esa versión (spec 0090)."""
    datos_actuales(fresco, solo_datos=True)
    with _cerrojo:
        marca = f'"{_cache["version"]}"'
        if not fresco and conocida == marca:
            return marca, None
        if _cache["vistas"] is None:
            _cache["vistas"] = build_dashboard.vistas_pagina(_cache["datos"])
        return marca, {**_cache["datos"], "V": _cache["vistas"]}


# Sincronización con Garmin (spec 0058): siempre estas dos órdenes, sin nada de la petición y sin --borrar-eliminadas
SCRIPTS_SYNC = ("garmin_sync.py", "garmin_details.py")
LIMITE_SYNC = 600  # segundos para las dos juntas
_sync = threading.Lock()


def _ejecutar(script, segundos):
    """Lanza uno de SCRIPTS_SYNC con el mismo Python, sin ventana. Devuelve (código, salida, errores)."""
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT, env=entorno, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=segundos,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, r.stdout, r.stderr


def sincronizar(ejecutar=None):
    """garmin_sync.py y después garmin_details.py, una sola vez a la vez. Devuelve solo el resumen de recuentos."""
    ejecutar = ejecutar or _ejecutar  # las comprobaciones cambian _ejecutar por uno falso, sin Garmin
    if not _sync.acquire(blocking=False):
        raise Mala(409, "Ya se está sincronizando.")
    try:
        inicio, resumen = time.monotonic(), None
        for script in SCRIPTS_SYNC:
            quedan = LIMITE_SYNC - (time.monotonic() - inicio)
            try:
                if quedan <= 0:
                    raise subprocess.TimeoutExpired(script, LIMITE_SYNC)
                codigo, salida, errores = ejecutar(script, quedan)
            except subprocess.TimeoutExpired:
                raise Mala(504, "La sincronización ha tardado más de 10 minutos y se ha cortado. Vuelve a intentarlo.") from None
            if codigo:
                raise Mala(502, motivo(errores))
            if resumen is None:
                # La línea «Sync OK (...)» solo lleva recuentos: días, actividades y huecos
                resumen = next((l.strip() for l in salida.splitlines() if l.startswith("Sync OK")), None)
        with _cerrojo:
            _cache["huella"] = None  # la siguiente lectura vuelve a Supabase
        return {"ok": True, "resumen": resumen or "Sincronización terminada."}
    finally:
        _sync.release()


def pagina_error(mensaje):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Mis entrenamientos</title></head><body style="font:16px system-ui,sans-serif;max-width:560px;margin:40px auto;padding:0 16px">'
            f"<h1>No se pueden leer los datos</h1><p>{_html.escape(mensaje)}</p>"
            "<p>Comprueba la conexión y vuelve a cargar la página. El último dashboard generado sigue en <code>dashboard.html</code>.</p>"
            "</body></html>").encode("utf-8")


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
        usuario = usuario_actual(con)
        if metodo == "GET":
            return [_nota(f) for f in con.run(f"SELECT {CAMPOS} FROM garmin.notas WHERE user_id = :u ORDER BY fecha DESC, id",
                                              u=usuario)]
        if metodo == "POST":
            filas = con.run("INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (:u, CAST(:f AS DATE), :t) "
                            f"RETURNING {CAMPOS}", u=usuario, **parametros)
        elif metodo == "PATCH":
            filas = con.run("UPDATE garmin.notas SET texto = :t, modificada = now() WHERE user_id = :u AND id = :i "
                            f"RETURNING {CAMPOS}", u=usuario, **parametros)
        else:
            filas = con.run(f"DELETE FROM garmin.notas WHERE user_id = :u AND id = :i RETURNING {CAMPOS}", u=usuario, i=nota_id)
        if not filas:
            raise Mala(404, "Esa nota ya no existe.")
        return [_nota(f) for f in filas]
    finally:
        con.close()


# Agenda de comidas (spec 0064): como las notas, y con el momento del día (1 desayuno … 5 cena, 6 otro)
def _comida(fila):
    return {"id": fila[0], "fecha": fila[1].isoformat(), "momento": fila[2], "texto": fila[3]}


def _momento(datos):
    m = datos.get("momento")
    if type(m) is not int or not 1 <= m <= 6:
        raise Mala(400, "El momento del día no es válido.")
    return m


def parametros_comida(metodo, comida_id, datos):
    """Los datos ya validados de una petición, antes de tocar la base de datos."""
    if metodo == "POST":
        fecha = _fecha(datos)
        if fecha > date.today().isoformat():
            raise Mala(400, "No se apuntan comidas de días que no han llegado.")
        return {"f": fecha, "m": _momento(datos), "t": _texto(datos)}
    if metodo == "PATCH":
        return {"m": _momento(datos), "t": _texto(datos), "i": comida_id}
    return {"i": comida_id} if metodo == "DELETE" else {}


def operar_comidas(metodo, comida_id, datos):
    parametros = parametros_comida(metodo, comida_id, datos)
    con = conectar()
    try:
        usuario = usuario_actual(con)
        if metodo == "GET":
            return [_comida(f) for f in con.run(
                f"SELECT {CAMPOS_COMIDA} FROM garmin.comidas WHERE user_id = :u ORDER BY fecha DESC, momento, id", u=usuario)]
        if metodo == "POST":
            filas = con.run("INSERT INTO garmin.comidas (user_id, fecha, momento, texto) "
                            f"VALUES (:u, CAST(:f AS DATE), :m, :t) RETURNING {CAMPOS_COMIDA}", u=usuario, **parametros)
        elif metodo == "PATCH":
            filas = con.run("UPDATE garmin.comidas SET momento = :m, texto = :t, modificada = now() "
                            f"WHERE user_id = :u AND id = :i RETURNING {CAMPOS_COMIDA}", u=usuario, **parametros)
        else:
            filas = con.run(f"DELETE FROM garmin.comidas WHERE user_id = :u AND id = :i RETURNING {CAMPOS_COMIDA}",
                            u=usuario, **parametros)
        if not filas:
            raise Mala(404, "Ese apunte ya no existe.")
        return [_comida(f) for f in filas]
    finally:
        con.close()


class Manejador(BaseHTTPRequestHandler):
    server_version = "NotasLocal"

    def log_message(self, *_):
        pass  # ni las direcciones ni el texto de las notas o las comidas se escriben en ningún registro

    def _responder(self, estado, cuerpo, tipo="application/json; charset=utf-8", marca=None):
        if not isinstance(cuerpo, bytes):
            cuerpo = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
        try:
            self.send_response(estado)
            if estado != 304:  # «sin cambios» no lleva cuerpo
                self.send_header("Content-Type", tipo)
                self.send_header("Content-Length", str(len(cuerpo)))
            if marca:
                self.send_header("ETag", marca)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(cuerpo)
        except CORTADA:
            self.close_connection = True  # sin 500 ni traza: la conexión ya no existe

    def _atender(self):
        metodo = self.command
        puerto = self.server.server_address[1]
        propios = {f"127.0.0.1:{puerto}", f"localhost:{puerto}"}
        # Otra web abierta en el navegador no puede usar este programa: se mira a quién va dirigida y de dónde viene
        origen = self.headers.get("Origin")
        if self.headers.get("Host") not in propios or (origen and origen.removeprefix("http://") not in propios):
            raise Mala(403, "Petición no permitida.")
        ruta, _, consulta = self.path.partition("?")
        fresco = "fresco=1" in consulta.split("&")
        if metodo == "GET" and ruta in ("/", "/dashboard.html"):
            try:
                return self._responder(200, con_actualizacion_web(con_aviso_de_codigo(datos_actuales(fresco)[1])), "text/html; charset=utf-8")
            except (ErrorDatos, PlanError) as e:
                return self._responder(503, pagina_error(str(e)), "text/html; charset=utf-8")
        if metodo == "GET" and ruta == "/api/datos":
            if self.headers.get("X-Notas") != "1":
                raise Mala(403, "Petición no permitida.")
            try:
                marca, datos = respuesta_datos(fresco, self.headers.get("If-None-Match"))
                if datos is None:
                    return self._responder(304, b"", marca=marca)
                return self._responder(200, datos, marca=marca)
            except ErrorDatos as e:
                raise Mala(503, str(e)) from None
        if metodo == "GET" and ruta == "/api/docs":
            return self._responder(200, PAGINA_DOCS, "text/html; charset=utf-8")
        if metodo == "GET" and ruta == "/api/openapi.json":
            # El servidor de la descripción es la misma dirección por la que se ha pedido (ya comprobada arriba),
            # para que Swagger no haga peticiones a otro origen
            api = json.loads(FICHEROS_DOCS[ruta][0].read_text(encoding="utf-8"))
            api["servers"] = [{**api["servers"][0], "url": "http://" + self.headers.get("Host")}]
            return self._responder(200, api)
        if metodo == "GET" and ruta in FICHEROS_DOCS:
            fichero, tipo = FICHEROS_DOCS[ruta]
            return self._responder(200, fichero.read_bytes(), tipo)
        if ruta == "/api/sincronizar":
            if self.headers.get("X-Notas") != "1":
                raise Mala(403, "Petición no permitida.")
            if metodo != "POST":
                raise Mala(405, "Operación no válida.")
            return self._responder(200, sincronizar())
        m = re.fullmatch(r"/api/(notas|comidas)(?:/(\d{1,15}))?", ruta)
        if not m:
            raise Mala(404, "No existe.")
        # La cabecera propia obliga al navegador a pedir permiso antes si viene de otra web, y no se le da
        if self.headers.get("X-Notas") != "1":
            raise Mala(403, "Petición no permitida.")
        nota_id = int(m[2]) if m[2] else None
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
        self._responder(200, (operar if m[1] == "notas" else operar_comidas)(metodo, nota_id, datos))

    def _servir(self):
        try:
            self._atender()
        except Mala as e:
            self._responder(e.estado, {"error": str(e)})
        except PlanError as e:
            self._responder(503, {"error": f"Sin conexión con la base: {e}."})
        except Exception as e:  # el detalle puede llevar datos de la conexión: no se envía
            self._responder(500, {"error": f"No se ha podido completar ({type(e).__name__})."})

    do_GET = do_POST = do_PATCH = do_DELETE = _servir


class Servidor(ThreadingHTTPServer):
    allow_reuse_address = False  # en Windows, True dejaría abrir dos programas en el mismo puerto

    def handle_error(self, request, client_address):
        # Un corte del navegador al leer la petición no es una avería: sin traza en la ventana (spec 0075)
        if isinstance(sys.exc_info()[1], CORTADA):
            return
        super().handle_error(request, client_address)


def separado():
    """True si se ha pedido el frontend y el backend nuevos (spec 0089)."""
    return os.environ.get("GARMIN_LEGACY_DASHBOARD") == "0"


def _ocupado(puerto):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", puerto)) == 0


def orden_api():
    """La API nueva, solo en 127.0.0.1 y sin registro de direcciones."""
    return [sys.executable, "-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", "127.0.0.1",
            "--port", str(PUERTO), "--log-level", "warning", "--no-access-log"]


def abrir_separado(abrir, lanzar=subprocess.Popen, ocupado=_ocupado, servidor=serve.crear, montar=ensamblar.construir_dist):
    """Arranca la API y el servidor del frontend y espera; al terminar cierra los dos. Las pruebas cambian las piezas."""
    direccion = f"http://127.0.0.1:{PUERTO_WEB}/"
    ocupados = [p for p in (PUERTO_WEB, PUERTO) if ocupado(p)]
    if ocupados:
        print(f"El puerto {ocupados[0]} ya está en uso: cierra el dashboard que esté abierto y vuelve a intentarlo.")
        return 1
    estatico = servidor(PUERTO_WEB, montar(origen_api=os.environ.get("GARMIN_API_ORIGIN")))
    api = None
    try:
        api = lanzar(orden_api(), cwd=ROOT)
        threading.Thread(target=estatico.serve_forever, daemon=True).start()
        print(f"Dashboard en {direccion}  (deja esta ventana abierta; ciérrala para terminar)", flush=True)
        if abrir:
            webbrowser.open(direccion)
        codigo = api.wait()
        print("La API se ha cerrado.")
        return codigo
    except KeyboardInterrupt:
        return 0
    finally:
        if api is not None and api.poll() is None:
            api.terminate()
            api.wait()
        estatico.shutdown()
        estatico.server_close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--abrir", action="store_true", help="abrir el dashboard en el navegador")
    ap.add_argument("--puerto", type=int, default=PUERTO)
    args = ap.parse_args()
    if separado():
        return abrir_separado(args.abrir)  # puertos fijos: la API solo admite el frontend de 5180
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
