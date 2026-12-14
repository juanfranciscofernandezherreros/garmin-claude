"""T057: las vistas de la API dan lo mismo que los cálculos de ui/*.js que van a sustituir. DATOS INVENTADOS.

Lo que viene de la proyección ya se compara con los casos de referencia de backend/tests/golden; aquí, lo propio de la web: Peso, Artículos,
coherencia y comparar dos actividades. Sin Node se omite la comparación.
"""
import json
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from app.domain.errors import NoExiste
from app.services import proyeccion_vistas, vistas_service
from backend.tests.integration.entradas_sinteticas import GENERADO, HOY, RAIZ, diferencias, entradas

MOMENTO = datetime.fromisoformat(GENERADO).astimezone()
FICHEROS = ["formato.js", "tipos.js", "plan.js", "nutricion.js", "peso.js", "articulos.js", "comparar.js"]
GUION = """
const fs=require('fs'),vm=require('vm'),path=require('path');
const E=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const codigo=E.ficheros.map(f=>fs.readFileSync(path.join(E.ui,f),'utf8')).join('\\n;\\n');
const L=vm.runInNewContext(codigo+'\\n;({basculaDatos,articulos,articuloVista,coherencia,compararActividades,'+
 'resumenComparacion,textoParaClaude,fmtValorCmp,fmtDifCmp,fmtPctCmp})',{PL:E.PL,D:E.D});
const pares=E.pares.map(([i,j])=>{const c=L.compararActividades(E.D[i],E.D[j]);
 const filas=(c.filas||[]).map(f=>({...f,texto:{ref:L.fmtValorCmp(f.clave,f.ref),nueva:L.fmtValorCmp(f.clave,f.nueva),
  dif:L.fmtDifCmp(f.clave,f.dif),pct:L.fmtPctCmp(f.pct)}}));
 return {...c,filas,avisos:c.avisos||[],resumen:L.resumenComparacion(c),texto:L.textoParaClaude(c)}});
process.stdout.write(JSON.stringify({peso:L.basculaDatos(E.hoy),articulos:L.articulos().map(a=>L.articuloVista(a.id)),
 coherencia:L.coherencia(E.hoy),pares}));
"""


def datos(variante="completa"):
    D, X, PL = json.loads(json.dumps(entradas(variante), ensure_ascii=False))
    PL["bascula"] = [{"fecha": (HOY - timedelta(days=20)).isoformat(), "peso": 71.25, "grasa": 20.0, "basal": 1600},
                     {"fecha": (HOY - timedelta(days=6)).isoformat(), "peso": 70.4, "grasa": 20.5, "basal": None}]
    # Dos carreras comparables con distancias distintas, además de las inventadas de siempre
    base = {"type": "running", "activityName": "Inventada", "duration": 1800, "averageHR": 150, "maxHR": 170,
            "elevationGain": 20, "calories": 300, "averageSpeed": 2.9}
    D += [{**base, "activityId": 9001, "startTimeLocal": "2026-01-10 08:00:00", "distance": 5000},
          {**base, "activityId": 9002, "startTimeLocal": "2026-02-10 08:00:00", "distance": 5100,
           "averageSpeed": 3.1, "averageHR": 146},
          {**base, "activityId": 9003, "startTimeLocal": "2026-03-10 08:00:00", "distance": 12000,
           "averageHR": None}]
    return D, X, PL


def de_javascript(D, PL, pares):
    with tempfile.TemporaryDirectory() as carpeta:
        entrada, guion = Path(carpeta) / "e.json", Path(carpeta) / "g.js"
        entrada.write_text(json.dumps({"D": D, "PL": PL, "hoy": HOY.isoformat(), "pares": pares, "ficheros": FICHEROS,
                                       "ui": str(RAIZ / "ui")}, ensure_ascii=False), encoding="utf-8")
        guion.write_text(GUION, encoding="utf-8")
        r = subprocess.run([shutil.which("node"), str(guion), str(entrada)], check=True, capture_output=True,
                           timeout=120)
        return json.loads(r.stdout.decode("utf-8"))


def normal(o):
    """Los números como llegan al navegador: sin distinguir 5 de 5.0."""
    return json.loads(json.dumps(proyeccion_vistas._como_json_de_js(o), ensure_ascii=False))


@unittest.skipUnless(shutil.which("node"), "sin Node no se puede comparar con ui/*.js")
class EquivalenciaTest(unittest.TestCase):
    def test_peso_articulos_y_coherencia(self):
        for variante in ("completa", "escasa"):
            with self.subTest(variante=variante):
                D, X, PL = datos(variante)
                if variante == "escasa":
                    PL["bascula"] = []
                views = normal(vistas_service.componer(D, X, PL, MOMENTO)["views"])
                js = de_javascript(D, PL, [])
                if "columnas" in views["peso"]:  # el IMC es posterior a ui/peso.js (spec 0101)
                    views["peso"]["columnas"] = [c for c in views["peso"]["columnas"] if c["clave"] != "imc"]
                for clave in ("peso", "articulos", "coherencia"):
                    self.assertEqual(diferencias(js[clave], views[clave], clave), [], clave)

    def test_comparar_todas_las_parejas(self):
        D, _, PL = datos()
        pares = [(i, j) for i in range(len(D)) for j in range(len(D)) if i != j]
        js = de_javascript(D, PL, pares)["pares"]
        comparables = 0
        for (i, j), esperado in zip(pares, js):
            obtenido = normal(vistas_service.comparacion(D, D[i]["activityId"], D[j]["activityId"]))
            comparables += obtenido["comparable"]
            self.assertEqual(diferencias(esperado, obtenido, f"{i}-{j}"), [])
        self.assertGreater(comparables, 3)
        self.assertLess(comparables, len(pares))


class VistasTest(unittest.TestCase):
    def test_forma_de_la_respuesta(self):
        D, X, PL = datos()
        r = vistas_service.componer(D, X, PL, MOMENTO)
        self.assertEqual(set(r), {"version", "generated_at", "today", "views"})
        self.assertEqual((r["version"], r["today"]), (proyeccion_vistas.VERSION, HOY.isoformat()))
        proyeccion = proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat())
        self.assertEqual(set(r["views"]) - set(proyeccion), {"peso", "articulos", "coherencia"})
        for clave in proyeccion:
            self.assertEqual(r["views"][clave], proyeccion[clave], clave)
        fechas = [b for a in r["views"]["articulos"] for b in a["bloques"] if b["tipo"] == "fechas"]
        self.assertTrue(fechas[0]["dias"])

    def test_no_modifica_lo_que_recibe(self):
        D, X, PL = datos()
        antes = json.dumps([D, X, PL], sort_keys=True)
        vistas_service.componer(D, X, PL, MOMENTO)
        self.assertEqual(json.dumps([D, X, PL], sort_keys=True), antes)

    def test_identificadores_guardados_como_texto(self):
        D = [{**r, "activityId": str(r["activityId"])} for r in entradas()[0]]
        a, b = int(D[0]["activityId"]), int(D[1]["activityId"])
        self.assertIn("comparable", vistas_service.comparacion(D, a, b))

    def test_actividad_que_no_existe(self):
        D, _, _ = datos()
        with self.assertRaises(NoExiste):
            vistas_service.comparacion(D, 9001, 123456)


if __name__ == "__main__":
    unittest.main()
