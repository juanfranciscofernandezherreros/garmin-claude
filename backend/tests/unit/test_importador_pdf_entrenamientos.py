"""Spec 0098, historia 1: leer el PDF mensual. PDF inventados, IA simulada y ninguna llamada a Garmin ni a la red."""
import io
import json
import unittest
import urllib.error
from dataclasses import replace
from unittest import mock

from app.integrations import ollama_local
from app.services import importador_pdf_entrenamientos as imp
from backend.tests.unit.dobles_pdf import RepoMemoria, ia, paso, sesion
from backend.tests.unit.pdf_sintetico import RODAJE, SEMANAS, SERIES, calendario, pdf

TITULO = "CLUB INVENTADO - ENERO 2099"
SESIONES = {(0, 1): RODAJE, (1, 2): SERIES, (2, 6): ["Descanso"], (4, 6): ["Rodaje", "40 min"]}
LEYENDA = ["Leyenda: texto que no es de ningun dia y ocupa casi todo el ancho de la hoja inventada"]


def hoja(**cambios):
    opciones = {"titulo": TITULO, "semanas": SEMANAS, "sesiones": SESIONES, "pie": LEYENDA, **cambios}
    return calendario(**opciones)


def interpretar(datos, respuesta=ia):
    return imp.Importador(RepoMemoria(), respuesta).interpretar(datos)


class SinGarmin(unittest.TestCase):
    """Cargar e interpretar no puede tocar Garmin."""

    def setUp(self):
        garmin = mock.patch("app.integrations.garmin_client.conectar", side_effect=AssertionError("Garmin"))
        garmin.start()
        self.addCleanup(garmin.stop)


class CalendarioTest(SinGarmin):
    def test_la_fecha_sale_de_la_casilla_y_x_es_miercoles(self):
        casillas = imp.casillas(imp.extraer_paginas(pdf([hoja()])))
        self.assertEqual([(c.fecha.isoformat(), imp.LETRAS[c.columna], c.lineas[0]) for c in casillas], [
            ("2098-12-30", "M", "Rodaje"), ("2099-01-07", "X", "Series"), ("2099-01-18", "D", "Descanso"),
            ("2099-02-01", "D", "Rodaje")])
        self.assertEqual(casillas[1].lineas, SERIES)
        self.assertNotIn("Leyenda", "".join(c.texto for c in casillas))

    def test_el_orden_de_extraccion_no_cambia_el_resultado(self):
        self.assertEqual(imp.casillas(imp.extraer_paginas(pdf([hoja(desordenar=True)]))),
                         imp.casillas(imp.extraer_paginas(pdf([hoja()]))))

    def test_varias_paginas_completas_y_en_orden(self):
        primera = hoja(semanas=SEMANAS[:2], sesiones={(0, 1): RODAJE, (1, 2): SERIES}, pie=())
        segunda = hoja(titulo="", semanas=SEMANAS[2:4], sesiones={(0, 2): SERIES, (1, 0): RODAJE}, pie=())
        resultado = interpretar(pdf([primera, segunda]))
        self.assertEqual([s["fecha"] for s in resultado["sesiones"]],
                         ["2098-12-30", "2099-01-07", "2099-01-14", "2099-01-19"])
        self.assertEqual([s["destacada"] for s in resultado["sesiones"]], [False, True, True, False])

    def test_sin_anio_o_con_numeros_que_no_cuadran_no_se_propone_fecha(self):
        for cambios in ({"titulo": "CLUB INVENTADO - ENERO"}, {"titulo": "CLUB INVENTADO - FEBRERO 2099"}):
            with self.subTest(cambios=cambios):
                sesiones = interpretar(pdf([hoja(**cambios)]))["sesiones"]
                self.assertEqual(len(sesiones), 3)
                for s in sesiones:
                    self.assertIsNone(s["fecha"])
                    self.assertFalse(s["publicable"])
                    self.assertTrue(s["compatible"])  # se puede crear si la persona pone la fecha

    def test_texto_que_invade_varias_casillas_queda_ambiguo(self):
        largas = {(1, 2): ["Series 6 x 400 m rec 90 seg y un texto que se mete en la casilla siguiente"]}
        s, = interpretar(pdf([hoja(sesiones=largas, pie=())]))["sesiones"]
        self.assertIsNone(s["fecha"])
        self.assertFalse(s["publicable"])

    def test_caracteres_mal_extraidos_se_avisan(self):
        paginas = imp.extraer_paginas(pdf([hoja(sesiones={(1, 2): ["Series"]}, pie=())]))
        paginas[0] = [replace(p, texto="Series \ufffd") if p.texto == "Series" else p for p in paginas[0]]
        self.assertIn("texto_ambiguo", imp.sesiones_de(paginas, ia)[0]["avisos"])

    def test_columnas_de_anchos_distintos_con_el_numero_en_la_esquina(self):
        bordes = [30, 175, 232, 402, 460, 520, 715, 806]  # como un calendario real: X ancha y M, J, V estrechas
        textos = [(300, 560, "CLUB INVENTADO - ENERO 2099")]
        textos += [((a + b) // 2, 520, d) for d, a, b in zip(imp.LETRAS, bordes, bordes[1:])]
        for y, dias in ((500, SEMANAS[0]), (420, SEMANAS[1])):
            textos += [(b - 12, y, str(d)) for d, b in zip(dias, bordes[1:])]
        textos += [(bordes[0] + 4, 390, "Rodaje largo por la orilla"), (bordes[2] + 4, 395, "Series en la pista"),
                   (bordes[2] + 4, 383, "6 x 400 m"), (bordes[3] + 4, 390, "Descanso"), (bordes[5] + 60, 385, "Trote")]
        casillas = imp.casillas(imp.extraer_paginas(pdf([textos])))
        self.assertEqual([(c.fecha.isoformat(), imp.LETRAS[c.columna], c.lineas, c.ambigua) for c in casillas], [
            ("2099-01-05", "L", ["Rodaje largo por la orilla"], False),
            ("2099-01-07", "X", ["Series en la pista", "6 x 400 m"], False),
            ("2099-01-08", "J", ["Descanso"], False), ("2099-01-10", "S", ["Trote"], False)])

    def test_pdf_no_valido(self):
        from pypdf import PdfReader, PdfWriter
        cifrado = io.BytesIO()
        escritor = PdfWriter(clone_from=PdfReader(io.BytesIO(pdf([hoja()]))))
        escritor.encrypt("clave-inventada", algorithm="RC4-128")
        escritor.write(cifrado)
        casos = {"no es un PDF": b"hola", "dañado": b"%PDF-1.4\nbasura", "cifrado": cifrado.getvalue(),
                 "sin texto": pdf([[]]), "sin calendario": pdf([[(30, 500, "Carta sin calendario")]])}
        for nombre, datos in casos.items():
            with self.subTest(nombre), self.assertRaises(imp.PdfNoValido):
                interpretar(datos)

    def test_sin_sesiones_no_se_guarda_nada(self):
        repo = RepoMemoria()
        with self.assertRaises(imp.SinSesiones):
            imp.Importador(repo, ia).interpretar(pdf([hoja(sesiones={(2, 6): ["Descanso"]})]))
        self.assertEqual(repo.importaciones, {})


class NotacionTest(SinGarmin):
    """La notación de los calendarios de club se lee sin IA."""

    def una(self, *lineas):
        def sin_ia(_):
            raise AssertionError("no tenía que preguntar a la IA")
        resultado = interpretar(pdf([hoja(sesiones={(1, 2): list(lineas)}, pie=())]), sin_ia)
        return resultado["sesiones"][0]

    def resumen(self, pasos):
        return [(p["repeticiones"], self.resumen(p["pasos"])) if p["tipo"] == "repeat" else (p["tipo"], p["valor"])
                for p in pasos]

    def test_series_encadenadas_con_su_descanso(self):
        s = self.una("- Calentamiento y TC.", "- Series: 1 x 1.200 (rec 2:30) +", "3 x 300 (rec 1:15)",
                     "- Soltar 3' y estiramientos")
        self.assertEqual((s["fecha"], s["publicable"], s["destacada"]), ("2099-01-07", True, True))
        self.assertEqual(self.resumen(s["pasos"]), [
            ("warmup", None), ("interval", 1200), ("recovery", 150),
            (3, [("interval", 300), ("recovery", 75)]), ("cooldown", 180)])

    def test_bloques_se_avisan_para_revisarlos(self):
        s = self.una("- Series: 2 x (800 + 400)", "(rec 2') Bloque 3:00")
        self.assertEqual(self.resumen(s["pasos"]), [
            (2, [("interval", 800), ("recovery", 120), ("interval", 400), ("recovery", 180)])])
        self.assertFalse(s["publicable"])
        self.assertTrue(s["compatible"])

    def test_rodaje_sin_contar_la_cadencia_como_duracion(self):
        s = self.una("- 12' calentamiento.", "- Rodaje controlado 25' subiendo cada 5' de ritmo", "- Estiramientos.")
        self.assertEqual(self.resumen(s["pasos"]), [("warmup", 720), ("interval", 1500)])
        self.assertEqual(s["nombre"], "Rodaje 25 min")

    def test_una_carrera_o_un_descanso_no_llegan_a_la_ia(self):
        s = self.una("TROFEO INVENTADO", "10 km")
        self.assertEqual((s["deporte"], s["compatible"], s["pasos"]), ("otro", False, []))
        casilla = imp.casillas(imp.extraer_paginas(pdf([hoja(sesiones={(1, 2): ["Descanso"]}, pie=())])))
        self.assertEqual(imp._leer_casilla(casilla[0].lineas, casilla[0].texto, None), [])

    def test_lo_que_no_se_entiende_entero_va_a_la_ia(self):
        preguntado = []
        interpretar(pdf([hoja(sesiones={(1, 2): ["- Series: 6 x 400 en cuesta fuerte"]}, pie=())]),
                    lambda texto: preguntado.append(texto) or ia("Series"))
        self.assertEqual(preguntado, ["- Series: 6 x 400 en cuesta fuerte"])


class RespaldoTest(SinGarmin):
    def una(self, cruda, lineas=SERIES):
        resultado = interpretar(pdf([hoja(sesiones={(1, 2): lineas}, pie=())]), lambda _: {"sesiones": [cruda]})
        return resultado["sesiones"][0]

    def test_series_del_miercoles_con_sus_pasos(self):
        s = self.una(ia("Series")["sesiones"][0])
        self.assertEqual((s["fecha"], s["publicable"], s["destacada"], s["avisos"]), ("2099-01-07", True, True, []))
        grupo, = s["pasos"]
        self.assertEqual((grupo["repeticiones"], [p["valor"] for p in grupo["pasos"]]), (6, [400.0, 90.0]))

    def test_no_se_inventan_pasos_ritmos_ni_cantidades(self):
        casos = {"extracto que no está": paso("warmup", "time", 600, "10 min de calentamiento"),
                 "cantidad que no está": paso("warmup", "time", 600, "90 seg")}
        for nombre, inventado in casos.items():
            with self.subTest(nombre):
                s = self.una(sesion("Series", [paso("interval", "distance", 400, "400 m"), inventado]))
                self.assertEqual(len(s["pasos"]), 1)
                self.assertFalse(s["publicable"])
        s = self.una(sesion("Series", [paso("interval", "distance", 400, "400 m", ritmo_lento_s=270)]))
        self.assertIsNone(s["pasos"][0]["ritmo"])
        self.assertFalse(s["publicable"])

    def test_ritmo_escrito_en_el_pdf(self):
        s = self.una(sesion("Series", [paso("interval", "distance", 400, "400 m", ritmo_lento_s=270)]),
                     ["Series", "400 m a 4:30"])
        self.assertEqual(s["pasos"][0]["ritmo"], {"lento": 270, "rapido": 270})

    def test_lo_incompatible_no_se_puede_crear(self):
        una_vez = sesion("Series", [{"tipo": "repeat", "repeticiones": 1, "evidencia": "6 x 400 m",
                                     "pasos": [paso("interval", "distance", 400, "400 m")]}])
        casos = {"otro deporte": sesion("Bici", [], deporte="otro"), "estructura": una_vez,
                 "lo dice la IA": sesion("Series", [], estructura_compatible=False)}
        for nombre, cruda in casos.items():
            with self.subTest(nombre):
                s = self.una(cruda, ["Series", "1 x 6 x 400 m"])
                self.assertFalse(s["compatible"])
                self.assertFalse(s["publicable"])

    def test_una_casilla_demasiado_larga_no_se_puede_crear(self):
        larga = ["- Series: 6 x 400 m"] + ["- 10' calentamiento."] * 110
        casilla = imp.Casilla(1, 1, 2, None, larga)
        self.assertTrue(casilla.demasiado_larga)
        for cruda in (imp._leer_casilla(casilla.lineas, casilla.texto, None) or [{"deporte": "carrera"}]):
            s = imp.presentar(imp._sesion(cruda, casilla, 0))
            self.assertEqual((s["compatible"], s["publicable"]), (False, False))

    def test_la_ia_no_se_inventa_el_nombre_ni_el_deporte(self):
        s = self.una({**ia("Series")["sesiones"][0], "nombre": "Umbral en la montaña"})
        self.assertEqual(s["nombre"], "Series")
        s = self.una({**ia("Series")["sesiones"][0], "deporte": "otro"})
        self.assertIn(imp.AVISOS["deporte_sin_respaldo"], s["avisos"])
        self.assertFalse(s["publicable"])

    def test_json_no_valido_de_la_ia(self):
        def falla(texto):
            if "Rodaje" in texto:
                raise ollama_local.RespuestaNoValida
            return ia(texto)
        sesiones = interpretar(pdf([hoja()]), falla)["sesiones"]
        self.assertEqual([s["nombre"] for s in sesiones].count("Sin interpretar"), 2)

        def siempre(_):
            raise ollama_local.RespuestaNoValida
        with self.assertRaises(imp.SinSesiones):
            interpretar(pdf([hoja()]), siempre)


class Abridor:
    def __init__(self, cuerpo=None, error=None):
        self.cuerpo, self.error, self.peticiones = cuerpo, error, []

    def open(self, peticion, timeout):
        self.peticiones.append(peticion)
        if self.error:
            raise self.error
        return io.BytesIO(self.cuerpo)


class OllamaTest(unittest.TestCase):
    def test_solo_este_ordenador(self):
        for url in ("http://ejemplo.com:11434", "https://127.0.0.1", "http://127.0.0.1@ejemplo.com", "ftp://localhost"):
            with self.subTest(url), self.assertRaises(ollama_local.IaNoDisponible):
                ollama_local.direccion({"GARMIN_OLLAMA_URL": url})
        self.assertEqual(ollama_local.direccion({}), "http://127.0.0.1:11434")

    def test_pide_json_con_esquema_y_solo_texto(self):
        abridor = Abridor(json.dumps({"message": {"content": '{"sesiones": []}'}}).encode())
        self.assertEqual(ollama_local.interpretar("texto inventado", abridor), {"sesiones": []})
        cuerpo = json.loads(abridor.peticiones[0].data)
        self.assertEqual((cuerpo["format"], cuerpo["stream"], cuerpo["messages"][1]["content"]),
                         (ollama_local.ESQUEMA, False, "texto inventado"))

    def test_ausente_redirigido_o_respuesta_mala(self):
        for error in (urllib.error.URLError("rechazada"), TimeoutError()):
            with self.subTest(error=type(error).__name__), self.assertRaises(ollama_local.IaNoDisponible):
                ollama_local.interpretar("x", Abridor(error=error))
        self.assertIsNone(ollama_local._SinRedirecciones().redirect_request(None, None, 302, "", {}, ""))
        for cuerpo in (b"no json", b'{"message": {"content": "hola"}}', b'{"message": {"content": "[]"}}'):
            with self.subTest(cuerpo=cuerpo), self.assertRaises(ollama_local.RespuestaNoValida):
                ollama_local.interpretar("x", Abridor(cuerpo))


if __name__ == "__main__":
    unittest.main()
