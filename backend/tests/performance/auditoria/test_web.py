"""T023: la medición web no confunde un error con un éxito, no mide servidores ajenos y no sale a la red."""
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from backend.tests.performance.auditoria import aislamiento, medidas, web

LISTO = bool(shutil.which("node")) and (web.FRONTEND / "node_modules" / "@playwright").is_dir()
NADA = "postgresql://postgres:sin-clave@127.0.0.1:9/auditoria"


@unittest.skipUnless(LISTO, "faltan Node o las dependencias de la web")
class WebTest(unittest.TestCase):
    def setUp(self):
        self.carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-web-"))
        self.addCleanup(shutil.rmtree, self.carpeta, True)
        self.entorno = aislamiento.entorno_sintetico(NADA, self.carpeta)

    def correr(self, *extra):
        return web.correr(self.entorno, self.carpeta, "fixtures", "--muestras", "1", "--vistas", "movil",
                          "--temas", "light", "--pestanas", "actividad,notas", *extra)

    def test_con_fixtures_mide_carga_navegacion_e_interacciones(self):
        datos = self.correr()
        self.assertEqual(datos["fallos"], 0)
        ids = {e["scenario_id"].split(".", 3)[3] for e in datos["escenarios"]}
        self.assertEqual(ids, {"actividad.carga", "actividad.navegacion", "actividad.filtro", "actividad.detalle",
                               "notas.carga", "notas.navegacion"})
        ejecucion = medidas.Ejecucion("web-fixtures")
        web.anotar(ejecucion, datos)
        carga = ejecucion.datos["escenarios"][0]["metricas"]
        self.assertEqual((carga["cargaVisible"]["unidad"], carga["cargaVisible"]["n_exitoso"]), ("ms", 1))
        self.assertGreater(carga["transferido"]["p50"], 0)

    def test_base_caida_sin_datos_o_sin_api_son_fallos_no_tiempos(self):
        for caso in ("base-caida", "sin-datos", "sin-api"):
            with self.subTest(caso):
                datos = self.correr("--caso", caso)
                self.assertEqual(datos["fallos"], 2)
                for e in datos["escenarios"]:
                    self.assertEqual((e["muestras"], list(e["errores"])), ({}, ["enseña un error"]))

    def test_si_no_termina_a_tiempo_queda_como_fallo(self):
        datos = self.correr("--limite", "20")
        self.assertEqual(datos["fallos"], 2)
        for e in datos["escenarios"]:
            self.assertEqual((e["muestras"], list(e["errores"])), ({}, ["no termina a tiempo"]))

    def test_conectado_sin_marca_o_contra_un_servidor_ajeno_no_mide(self):
        salida = str(self.carpeta / "no.json")
        r = web.node(self.entorno, "--modo", "conectado", "--salida", salida, callado=True, limite=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("marca", r.stderr)
        if not aislamiento.puerto_libre(5182):
            self.skipTest("el puerto 5182 está ocupado")

        class Ajeno(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"items": []}')

        servidor = ThreadingHTTPServer(("127.0.0.1", 5182), Ajeno)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        r = web.node({**self.entorno, "AUDITORIA_MARCA": "marca-inventada"}, "--modo", "conectado",
                     "--salida", salida, callado=True, limite=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no es la instancia", r.stderr)
        self.assertFalse(Path(salida).exists())

    def test_el_navegador_no_sale_a_la_red(self):
        guion = ("const {lanzar} = require('./tests/performance/comun.cjs');"
                 "(async () => { const n = await lanzar(); try { await (await n.newPage())"
                 ".goto('http://example.invalid.test/'); process.exitCode = 3; }"
                 "catch (e) { console.log(e.message.includes('ERR_NAME_NOT_RESOLVED') ? 'bloqueado' : e.message); }"
                 "finally { await n.close(); } })();")
        r = subprocess.run([shutil.which("node"), "-e", guion], cwd=web.FRONTEND, env=self.entorno,
                           capture_output=True, text=True, encoding="utf-8", timeout=90)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "bloqueado"))

    def test_una_pestana_que_no_existe_se_rechaza(self):
        r = web.node(self.entorno, "--modo", "fixtures", "--salida", str(self.carpeta / "x.json"),
                     "--pestanas", "inventada", callado=True, limite=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no existe", r.stderr)


if __name__ == "__main__":
    unittest.main()
