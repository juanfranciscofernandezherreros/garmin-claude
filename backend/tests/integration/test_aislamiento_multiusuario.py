"""Aislamiento de extremo a extremo con la base desechable (spec 0106, T026 y T035). DATOS INVENTADOS.

La misma API que corre en Lambda (crear_app + lambda_handler.atender) con eventos v2, la comprobación real de la cuenta
en la base y el rol de ejecución con RLS. Cuentas: P (propietaria), A y B (ordinarias, B recién creada y sin nada).
"""
from backend.tests.integration.multiusuario_base import BaseMultiusuario


class Aislamiento(BaseMultiusuario):
    def test_notas_de_cada_cuenta_y_recursos_ajenos_indistinguibles(self):
        e, _, nota = self.pedir("A", "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "Nota inventada de A"})
        self.assertEqual(e, 200, nota)
        self.assertEqual(self.pedir("B", "GET", "/api/v1/notas")[2]["items"], [])
        ajena = self.pedir("B", "PATCH", f"/api/v1/notas/{nota['id']}", {"texto": "intrusa"})
        inexistente = self.pedir("B", "PATCH", "/api/v1/notas/999999", {"texto": "intrusa"})
        self.assertEqual((ajena[0], ajena[2]["code"]), (inexistente[0], inexistente[2]["code"]))
        self.assertEqual(ajena[0], 404)
        self.assertEqual(self.pedir("B", "DELETE", f"/api/v1/notas/{nota['id']}")[0], 404)
        self.assertEqual([n["texto"] for n in self.pedir("A", "GET", "/api/v1/notas")[2]["items"]], ["Nota inventada de A"])

    def test_misma_fecha_en_dos_cuentas(self):
        privacidad = {"finalidad": "salud", "aceptada": False, "version_aviso": "borrador-1"}
        self.pedir("B", "PUT", "/api/v1/cuenta/privacidad", privacidad)
        e, _, r = self.pedir("B", "PUT", "/api/v1/peso/2026-12-02", {"kg": 80.5})
        self.assertEqual((e, r["code"]), (400, "regla"), "sin permiso de salud no se guarda")
        for quien in ("A", "B"):
            self.pedir(quien, "PUT", "/api/v1/cuenta/privacidad", {**privacidad, "aceptada": True})
        for quien, kg in (("A", 70.5), ("B", 80.5)):
            self.assertEqual(self.pedir(quien, "PUT", "/api/v1/peso/2026-12-02", {"kg": kg})[0], 200)
        self.assertEqual([p["kg"] for p in self.pedir("A", "GET", "/api/v1/peso")[2]["items"]], [70.5])
        self.assertEqual(self.pedir("B", "DELETE", "/api/v1/peso/2026-12-02")[0], 200)
        self.assertEqual([p["kg"] for p in self.pedir("A", "GET", "/api/v1/peso")[2]["items"]], [70.5])

    def test_cuenta_nueva_sin_datos_ni_plan(self):
        e, _, d = self.pedir("B", "GET", "/api/v1/dashboard")
        self.assertEqual(e, 200, d)
        self.assertEqual((d["data"], d["details"], d["plan"], d["estado_datos"], d["estado_plan"]),
                         ([], {}, None, "sin_datos", "ausente"))
        self.assertEqual(d["capabilities"]["sincronizar"], False)
        e, _, v = self.pedir("B", "GET", "/api/v1/vistas")
        self.assertEqual((e, v["views"], v["estado_datos"]), (200, None, "sin_datos"))
        e, _, est = self.pedir("B", "GET", "/api/v1/estado")
        self.assertEqual((e, est["actividades"], est["estado_plan"]), (200, 0, "ausente"))
        e, _, plan = self.pedir("B", "GET", "/api/v1/plan")
        self.assertEqual((e, plan["code"]), (404, "sin_plan"))
        for ruta in ("/api/v1/vistas/actividad/1", "/api/v1/comparacion"):
            self.assertEqual(self.pedir("B", "GET", ruta, consulta="a=1&b=2")[0], 404, ruta)
        for ruta in ("/api/v1/notas", "/api/v1/comidas", "/api/v1/peso", "/api/v1/bascula", "/api/v1/seguimiento"):
            e, _, lista = self.pedir("B", "GET", ruta)
            self.assertEqual((e, lista["items"]), (200, []), ruta)

    def test_sin_plan_las_vistas_parciales_son_solo_suyas(self):
        """P6: sin plan, actividades y báscula propias; nada del plan ni de otra cuenta."""
        datos = ('{"activityId": %d, "activityName": "%s", "startTimeLocal": "2026-12-0%d 08:00:00", '
                 '"activityType": {"typeKey": "running"}, "distance": 8000, "duration": 2700}')
        for quien, ident, nombre, dia in (("A", 910001, "Rodaje inventado de A", 1), ("P", 910002, "De P", 2)):
            self._sql_sin_rol("INSERT INTO garmin.actividades (user_id, id, inicio, tipo, nombre, datos) "
                              "VALUES (:u, :i, :f, 'running', :n, CAST(:d AS JSONB))", u=self.ids[quien], i=ident,
                              f=f"2026-12-0{dia} 08:00", n=nombre, d=datos % (ident, nombre, dia))
        self._sql_sin_rol("INSERT INTO garmin.bascula (user_id, fecha, peso) VALUES (:u, '2026-12-01', 71.5)",
                          u=self.ids["A"])
        try:
            e, _, v = self.pedir("A", "GET", "/api/v1/vistas")
            self.assertEqual((e, v["views"], v["estado_plan"]), (200, None, "ausente"), v)
            parciales = v["parciales"]
            self.assertEqual([f["nombre"] for f in parciales["actividad"]["lista"]], ["Rodaje inventado de A"])
            self.assertEqual(list(parciales["hechas"]), ["2026-12-01"])
            self.assertFalse(parciales["peso"].get("vacio"))
            self.assertEqual(self.pedir("A", "GET", "/api/v1/vistas/actividad/910001")[0], 200)
            self.assertEqual(self.pedir("A", "GET", "/api/v1/vistas/actividad/910002")[0], 404)
            e, _, vb = self.pedir("B", "GET", "/api/v1/vistas")
            self.assertEqual((vb["parciales"]["actividad"]["lista"], vb["parciales"]["hechas"]), ([], {}))
            self.assertTrue(vb["parciales"]["peso"]["vacio"])
        finally:
            self._sql_sin_rol("DELETE FROM garmin.actividades WHERE id IN (910001, 910002)")
            self._sql_sin_rol("DELETE FROM garmin.bascula WHERE user_id = :u", u=self.ids["A"])

    def test_la_actividad_de_otra_cuenta_no_existe_para_esta(self):
        self._sql_sin_rol("INSERT INTO garmin.actividades (user_id, id, nombre, datos) VALUES (:u, 900001, 'De P', '{}')",
                          u=self.ids["P"])
        try:
            for quien in ("A", "B"):
                self.assertEqual(self.pedir(quien, "GET", "/api/v1/vistas/actividad/900001")[0], 404)
                self.assertEqual(self.pedir(quien, "GET", "/api/v1/estado")[2]["actividades"], 0)
        finally:
            self._sql_sin_rol("DELETE FROM garmin.actividades WHERE id = 900001")

    def test_etag_de_una_cuenta_no_sirve_para_otra(self):
        e, cab, _ = self.pedir("A", "GET", "/api/v1/estado")
        self.assertEqual(e, 200)
        self.assertEqual(self.pedir("A", "GET", "/api/v1/estado", **{"if-none-match": cab["etag"]})[0], 304)
        e, cab_b, _ = self.pedir("B", "GET", "/api/v1/estado", **{"if-none-match": cab["etag"]})
        self.assertEqual(e, 200)
        self.assertNotEqual(cab_b["etag"], cab["etag"])

    def test_rol_falso_o_identidad_inexistente_se_deniega(self):
        self.assertEqual(self.pedir("A", "GET", "/api/v1/notas", rol="propietario")[0], 403)
        self.ids["X"] = 987654
        try:
            self.assertEqual(self.pedir("X", "GET", "/api/v1/notas")[0], 403)
        finally:
            del self.ids["X"]
        self._sql_sin_rol("UPDATE garmin.identidades SET estado = 'suspendido' WHERE user_id = :u", u=self.ids["A"])
        try:
            self.assertEqual(self.pedir("A", "GET", "/api/v1/notas")[0], 403)
        finally:
            self._sql_sin_rol("UPDATE garmin.identidades SET estado = 'activo' WHERE user_id = :u", u=self.ids["A"])

    def test_sin_operaciones_publicas_o_con_evidencia_caducada_la_cuenta_ordinaria_no_entra(self):
        for limites in ('{"operaciones_publicas": false}', '{"evidencia_hasta": "2000-01-01T00:00:00Z"}'):
            with self.subTest(limites):
                previo = self._sql_sin_rol("SELECT limites::text FROM garmin.admision_cuenta")[0][0]
                self._sql_sin_rol("UPDATE garmin.admision_cuenta SET limites = limites || CAST(:l AS JSONB)", l=limites)
                try:
                    self.assertEqual(self.pedir("A", "GET", "/api/v1/notas")[0], 403)
                    self.assertEqual(self.pedir("P", "GET", "/api/v1/notas")[0], 200)  # la propietaria sigue
                finally:
                    self._sql_sin_rol("UPDATE garmin.admision_cuenta SET limites = CAST(:l AS JSONB)", l=previo)

    def test_el_usuario_no_se_puede_mandar_en_el_cuerpo_ni_en_la_consulta(self):
        e, _, r = self.pedir("A", "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "x", "user_id": self.ids["B"]})
        self.assertEqual(e, 422)
        self.pedir("A", "GET", "/api/v1/notas", consulta=f"user_id={self.ids['B']}")
        self.assertEqual(self._sql_sin_rol("SELECT count(*) FROM garmin.notas WHERE user_id = :u", u=self.ids["B"]), [[0]])

    def test_borrador_propio_y_publicacion_confirmada(self):
        e, _, b = self.pedir("B", "PUT", "/api/v1/plan/borrador/carreras/media", {"expected_version": 0, "datos": {"x": 1}})
        self.assertEqual((e, b["version"]), (200, 1), b)
        self.assertEqual(self.pedir("A", "GET", "/api/v1/plan/borrador")[0], 404)
        self.assertEqual(self.pedir("B", "PUT", "/api/v1/plan/borrador/carreras/media",
                                    {"expected_version": 0, "datos": {"x": 2}})[0], 409)
        e, _, r = self.pedir("B", "POST", "/api/v1/plan/borrador/publicar", {"confirmar": True, "version_borrador": 1})
        self.assertEqual((e, r["code"]), (400, "regla"), r)  # incompleto: no se publica nada
        self.assertEqual(self.pedir("B", "POST", "/api/v1/plan/borrador/publicar",
                                    {"confirmar": False, "version_borrador": 1})[0], 422)
        self.assertEqual(self._sql_sin_rol("SELECT count(*) FROM garmin.plan WHERE user_id = :u", u=self.ids["B"]), [[0]])
        self.assertEqual(self.pedir("B", "DELETE", "/api/v1/plan/borrador", consulta="expected_version=1")[0], 200)

    def test_cuenta_propia_sin_datos_internos(self):
        e, _, c = self.pedir("A", "GET", "/api/v1/cuenta")
        self.assertEqual(e, 200, c)
        self.assertEqual((c["estado"], c["capacidades"]["sincronizar"], c["privacidad"]), ("activo", False, {}))
        self.assertFalse({"user_id", "auth_subject", "rol", "email"} & set(c))
        e, _, c = self.pedir("A", "PATCH", "/api/v1/cuenta", {"nombre_visible": "Corredora inventada"})
        self.assertEqual((e, c["nombre_visible"]), (200, "Corredora inventada"))
        self.assertIsNone(self.pedir("B", "GET", "/api/v1/cuenta")[2]["nombre_visible"])
        self.assertEqual(self.pedir("A", "PATCH", "/api/v1/cuenta", {"rol": "propietario"})[0], 422)
        e, _, c = self.pedir("A", "PUT", "/api/v1/cuenta/privacidad",
                             {"finalidad": "salud", "aceptada": False, "version_aviso": "borrador-1"})
        self.assertEqual((e, c["privacidad"]["salud"]["aceptada"]), (200, False))
