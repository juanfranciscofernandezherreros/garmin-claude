"""Cuotas y admisión (spec 0106, T041, T042 y T047) sobre la base desechable. DATOS INVENTADOS, sin AWS.

Las reservas son atómicas, todo o nada, por mes y día UTC, con topes globales y por cuenta; la cuenta propietaria
cuenta pero no se bloquea; sin operaciones públicas abiertas, sin evidencia de coste vigente o sin hueco no se
admite nada (fallo cerrado). Los contadores en curso se devuelven; los mensuales, nunca.
"""
import threading

from app.repositories import cuotas
from backend.tests.integration.pg_efimero import BaseEfimera

ABIERTO = {"operaciones_publicas": True, "evidencia_hasta": "2999-01-01T00:00:00Z", "invocaciones_mes": 6,
           "invocaciones_usuario_mes": 4, "por_minuto_usuario": 10, "en_curso_usuario": 2, "en_curso_global": 4,
           "correos_dia": 3, "intentos_15min": 2}


class Cuotas(BaseEfimera):
    def setUp(self):
        self.sql("DELETE FROM garmin.cuotas_uso")
        self.sql("UPDATE garmin.admision_cuenta SET limites = CAST(:l AS JSONB)",
                 l='{"cuentas": 10, "operaciones_publicas": false}')

    def test_cerrado_por_defecto_y_sin_evidencia(self):
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "cerrado")
        cuotas.configurar(**{**ABIERTO, "evidencia_hasta": "2000-01-01T00:00:00Z"})
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "sin_evidencia")
        cuotas.configurar(**{k: v for k, v in ABIERTO.items() if k != "evidencia_hasta"}, evidencia_hasta="no-es-fecha")
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "sin_evidencia")
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.cuotas_uso WHERE unidad = 'publicas'"), [[0]])

    def test_la_propietaria_cuenta_pero_no_se_bloquea(self):
        for _ in range(3):
            self.assertEqual(cuotas.reservar_invocacion(1, True)[0], "ok")
        self.assertEqual(self.sql("SELECT contador FROM garmin.cuotas_uso WHERE unidad = 'propietario'"), [[3]])

    def test_topes_por_cuenta_global_y_en_curso_todo_o_nada(self):
        cuotas.configurar(**ABIERTO)
        resultados = []
        for _ in range(3):  # en curso por cuenta: 2
            resultados.append(cuotas.reservar_invocacion(2, False))
        self.assertEqual([r[0] for r in resultados], ["ok", "ok", "cupo"])
        # el rechazado no ha sumado nada en ningún contador
        self.assertEqual(self.sql("SELECT contador FROM garmin.cuotas_uso WHERE clave_opaca = 'global' "
                                  "AND unidad = 'publicas'"), [[2]])
        for _, periodo in resultados[:2]:
            cuotas.liberar_invocacion(2, periodo)
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "ok")
        cuotas.liberar_invocacion(2, resultados[0][1])
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "ok")  # 4 de 4 al mes para la cuenta 2
        cuotas.liberar_invocacion(2, resultados[0][1])
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "cupo")
        # global 6 al mes: la cuenta 3 llega a 2 más y se acaba
        estados = []
        for _ in range(3):
            r = cuotas.reservar_invocacion(3, False)
            estados.append(r[0])
            cuotas.liberar_invocacion(3, r[1])
        self.assertEqual(estados, ["ok", "ok", "cupo"])
        self.assertEqual(self.sql("SELECT contador FROM garmin.cuotas_uso WHERE clave_opaca = 'global' "
                                  "AND unidad = 'publicas'"), [[6]])

    def test_carrera_por_el_ultimo_hueco(self):
        cuotas.configurar(**{**ABIERTO, "invocaciones_mes": 3, "invocaciones_usuario_mes": 100,
                             "en_curso_usuario": 100, "en_curso_global": 100, "por_minuto_usuario": 100})
        resultados = []

        def pedir(usuario):
            resultados.append(cuotas.reservar_invocacion(usuario, False)[0])

        hilos = [threading.Thread(target=pedir, args=(10 + i,)) for i in range(8)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join(60)
        self.assertEqual(sorted(resultados), ["cupo"] * 5 + ["ok"] * 3)

    def test_intentos_de_autenticacion(self):
        cuotas.configurar(**ABIERTO)
        self.assertEqual([cuotas.reservar_intento("correo", "a@ejemplo.invalid") for _ in range(3)], [True, True, False])
        self.assertTrue(cuotas.reservar_intento("correo", "b@ejemplo.invalid"))
        self.assertFalse(cuotas.reservar_intento("correo", "c@ejemplo.invalid"), "3 correos al día en total")
        self.assertEqual([cuotas.reservar_intento("login", "d@ejemplo.invalid") for _ in range(3)], [True, True, False])
        self.assertFalse(cuotas.reservar_intento("otra", "x"))
        claves = [c for (c,) in self.sql("SELECT DISTINCT clave_opaca FROM garmin.cuotas_uso")]
        self.assertTrue(all(c == "global" or (len(c) == 64 and "@" not in c) for c in claves), "sin correos en claro")

    def test_sin_limite_configurado_vale_cero(self):
        cuotas.configurar(operaciones_publicas=True, evidencia_hasta="2999-01-01T00:00:00Z")
        self.sql("UPDATE garmin.admision_cuenta SET limites = limites - 'invocaciones_mes'")
        self.assertEqual(cuotas.reservar_invocacion(2, False)[0], "cupo")

    def test_informe_operativo_solo_recuentos(self):
        cuotas.configurar(**ABIERTO)
        cuotas.reservar_invocacion(1, True)
        informe = dict(self.sql("SELECT indicador, valor FROM garmin.informe_operativo()"))
        self.assertEqual(informe["invocaciones_propietario_mes"], 1)
        self.assertGreater(informe["bytes_esquema"], 0)
        self.assertTrue(all(isinstance(v, int) for v in informe.values()))
