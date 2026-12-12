"""P28 (T053-T056): la compilación en frío no toca la compilación local ni deja temporales."""
import hashlib
import tempfile
import unittest
from pathlib import Path

from backend.tests.performance.auditoria import arranque, compilacion


def instantanea(carpeta):
    return {p.relative_to(carpeta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(carpeta).rglob("*")) if p.is_file()}


class FrontFalso(tempfile.TemporaryDirectory):
    def __enter__(self):
        r = Path(super().__enter__())
        (r / "src").mkdir()
        (r / "src" / "a.tsx").write_text("a", encoding="utf-8")
        for f in ("index.html", "package.json", "package-lock.json"):
            (r / f).write_text(f, encoding="utf-8")
        (r / "node_modules" / "paquete").mkdir(parents=True)
        (r / "node_modules" / "paquete" / "x.js").write_text("x", encoding="utf-8")
        (r / "dist-react").mkdir()
        (r / "dist-react" / ".huella").write_text("preexistente", encoding="utf-8")
        (r / "dist-react" / "index.html").write_text("web local", encoding="utf-8")
        return r


class CompilacionTest(unittest.TestCase):
    def test_copia_las_entradas_y_enlaza_node_modules_sin_copiarlo(self):
        with FrontFalso() as origen, compilacion.Compilacion(origen) as c:
            self.assertTrue((c.raiz / "src" / "a.tsx").is_file())
            self.assertTrue((c.raiz / "node_modules" / "paquete" / "x.js").is_file())
            self.assertFalse((c.raiz / "dist-react").exists())
            self.assertEqual((c.raiz / "package-lock.json").stat().st_mtime, (origen / "package-lock.json").stat().st_mtime)

    def test_copia_los_fixtures_que_tsc_comprueba_y_no_la_cache_de_python(self):
        """P34: render.tsx importa tests/fixtures; sin ellos la compilación en frío fallaba con 0 muestras."""
        with FrontFalso() as origen:
            (origen / "tests" / "fixtures" / "__pycache__").mkdir(parents=True)
            (origen / "tests" / "fixtures" / "vistas.json").write_text("{}", encoding="utf-8")
            (origen / "tests" / "fixtures" / "__pycache__" / "g.pyc").write_text("x", encoding="utf-8")
            with compilacion.Compilacion(origen) as c:
                self.assertTrue((c.raiz / "tests" / "fixtures" / "vistas.json").is_file())
                self.assertFalse((c.raiz / "tests" / "fixtures" / "__pycache__").exists())

    def test_al_salir_se_borra_lo_propio_y_no_lo_enlazado(self):
        with FrontFalso() as origen:
            antes = instantanea(origen)
            with compilacion.Compilacion(origen) as c:
                raiz = c.raiz
            self.assertFalse(raiz.exists())
            self.assertEqual(instantanea(origen), antes)

    def test_con_una_excepcion_tambien_se_limpia(self):
        with FrontFalso() as origen:
            antes = instantanea(origen)
            with self.assertRaises(RuntimeError), compilacion.Compilacion(origen) as c:
                raiz = c.raiz
                (c.raiz / "dist-react").mkdir()
                raise RuntimeError("fallo de compilación")
            self.assertFalse(raiz.exists())
            self.assertEqual(instantanea(origen), antes)


class MontarTest(unittest.TestCase):
    def test_en_frio_compila_en_la_copia_y_no_toca_dist_react(self):
        with FrontFalso() as origen:
            antes, vistas = instantanea(origen / "dist-react"), []
            arranque.montar({}, "destino", True, aislar=lambda _: compilacion.Compilacion(origen),
                            cronometrar=lambda codigo, args, entorno: vistas.append((codigo, args)) or 1.0)
            codigo, args = vistas[0]
            self.assertIn("raiz=Path(sys.argv[2])", codigo)
            self.assertNotEqual(Path(args[1]), origen)
            self.assertEqual(instantanea(origen / "dist-react"), antes)
            self.assertFalse(Path(args[1]).exists())  # la copia ya no existe tras medir

    def test_si_la_compilacion_falla_la_copia_se_borra_y_el_error_sale(self):
        with FrontFalso() as origen:
            antes = instantanea(origen)
            copias = []

            def falla(codigo, args, entorno):
                copias.append(args[1])
                raise RuntimeError("npm run build ha fallado")
            with self.assertRaises(RuntimeError):
                arranque.montar({}, "d", True, aislar=lambda _: compilacion.Compilacion(origen), cronometrar=falla)
            self.assertFalse(Path(copias[0]).exists())
            self.assertEqual(instantanea(origen), antes)

    def test_la_reapertura_no_crea_copia(self):
        def no_debe(_):
            raise AssertionError("no se aísla en reapertura")
        arranque.montar({}, "d", False, aislar=no_debe, cronometrar=lambda *a: 1.0)


if __name__ == "__main__":
    unittest.main()
