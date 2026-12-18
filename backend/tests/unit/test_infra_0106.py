"""Spec 0106, T043: la plantilla versionada (no se despliega desde aquí). Comprobaciones de texto, sin AWS."""
import re
import unittest
from pathlib import Path

PLANTILLA = (Path(__file__).resolve().parents[3] / "infra" / "template.yaml").read_text(encoding="utf-8")


def recurso(nombre):
    m = re.search(rf"^  {nombre}:\n(.*?)(?=^  [A-Za-z]+:\n|^[A-Za-z]+:)", PLANTILLA, re.S | re.M)
    return m.group(1) if m else ""


class Plantilla0106(unittest.TestCase):
    def test_funcion_publica_apagada_por_defecto_y_acotada(self):
        self.assertRegex(PLANTILLA, r'HabilitarPublico:\n(?:.*\n)*?    Default: "no"')
        publica = recurso("PanelPublico")
        self.assertIn("Condition: ConPublico", publica)
        self.assertIn("Timeout: 15\n", publica)
        self.assertIn("MemorySize: 1024\n", publica)
        self.assertIn('GARMIN_API_PUBLICO: "1"', publica)
        self.assertIn("ReservedConcurrentExecutions: 4", publica)
        for prohibido in ("FunctionUrlConfig", "Events", "ProvisionedConcurrency", "AutoPublishAlias"):
            self.assertNotIn(prohibido, publica)
        self.assertIn("Timeout: 600", recurso("Panel"), "la del propietario no cambia")

    def test_amplify_solo_invoca_las_dos_funciones_y_nada_mas_nuevo(self):
        self.assertIn("Resource: !If [ConPublico, [!GetAtt Panel.Arn, !GetAtt PanelPublico.Arn], [!GetAtt Panel.Arn]]",
                      recurso("RolAmplify"))
        tipos = set(re.findall(r"^    Type: (AWS::[A-Za-z:]+)", PLANTILLA, re.M))
        self.assertEqual(tipos, {"AWS::Logs::LogGroup", "AWS::IAM::Role", "AWS::Serverless::Function"})


class Registros0106(unittest.TestCase):
    def test_sin_correos_ni_ips(self):
        from app.config.logging import redactar
        texto = redactar("fallo de a.b@ejemplo.invalid desde 10.0.0.1, fe80::1:2:3 y 2001:db8:0:0:0:0:2:1 a las 12:30:05")
        self.assertEqual(texto, "fallo de [correo] desde [ip], [ip] y [ip] a las 12:30:05")
