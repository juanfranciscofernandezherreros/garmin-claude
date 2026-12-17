"""Exportación y eliminación de la cuenta propia (spec 0106, T048, T050, T051 y T054). DATOS INVENTADOS.

Con la API de Lambda real sobre la base desechable. La reautenticación reciente y la fase del proveedor las hace el BFF
(app/_lib/cuenta.test.mjs); aquí, que la base y la API solo tocan la cuenta de la petición.
"""
from app.repositories import connection, identidades
from app.services import exportacion_cuenta
from backend.tests.integration.multiusuario_base import BaseMultiusuario

CLAVE = {"idempotency-key": "0f8d6c2e-1111-4a2b-9c3d-123456789abc"}


class Cuenta0106(BaseMultiusuario):
    def nueva(self, sujeto):
        """Una cuenta ordinaria de usar y tirar (las de la clase no se borran)."""
        self._sql_sin_rol("UPDATE garmin.admision_cuenta SET interruptor = true, limites = limites || '{\"cuentas\": 50}'")
        try:
            self.ids[sujeto] = identidades.admitir(sujeto, True)[0]
        finally:
            self._sql_sin_rol("UPDATE garmin.admision_cuenta SET interruptor = false")
        return sujeto

    def exportar_todo(self, quien):
        e, _, pagina = self.pedir(quien, "POST", "/api/v1/cuenta/exportacion", {"confirmar": True})
        self.assertEqual(e, 200, pagina)
        paginas = [pagina]
        while paginas[-1]["cursor"]:
            e, _, pagina = self.pedir(quien, "GET", "/api/v1/cuenta/exportacion", consulta=f"cursor={paginas[-1]['cursor']}")
            self.assertEqual(e, 200, pagina)
            paginas.append(pagina)
        return paginas

    def test_exporta_solo_lo_propio_paginado(self):
        q = self.nueva("exporta-1")
        otra = self.nueva("exporta-2")
        for i in range(205):
            self.pedir(q, "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": f"Nota inventada {i}"})
        self.pedir(otra, "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "De la otra cuenta"})
        paginas = self.exportar_todo(q)
        notas = [f["texto"] for p in paginas if p["tabla"] == "notas" for f in p["filas"]]
        self.assertEqual(len(notas), 205)
        self.assertEqual(sum(1 for p in paginas if p["tabla"] == "notas"), 2, "200 por página")
        self.assertNotIn("De la otra cuenta", notas)
        texto = str(paginas)
        for prohibido in ("user_id", "auth_subject", "sujeto", "token", "garmin_workout_id"):
            self.assertNotIn(prohibido, texto)

    def test_cursor_ajeno_manipulado_caducado_o_con_datos_cambiados(self):
        q, otra = self.nueva("cursor-1"), self.nueva("cursor-2")
        for i in range(201):
            self.pedir(q, "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": f"Nota {i}"})
        paginas = []
        e, _, p = self.pedir(q, "POST", "/api/v1/cuenta/exportacion", {"confirmar": True})
        while p["tabla"] != "notas":
            e, _, p = self.pedir(q, "GET", "/api/v1/cuenta/exportacion", consulta=f"cursor={p['cursor']}")
            paginas.append(p)
        cursor = p["cursor"]
        self.assertEqual(self.pedir(otra, "GET", "/api/v1/cuenta/exportacion", consulta=f"cursor={cursor}")[0], 404)
        manipulado = cursor[:-3] + ("aaa" if not cursor.endswith("aaa") else "bbb")
        self.assertEqual(self.pedir(q, "GET", "/api/v1/cuenta/exportacion", consulta=f"cursor={manipulado}")[0], 404)
        self.pedir(q, "POST", "/api/v1/notas", {"fecha": "2026-12-02", "texto": "Cambio a mitad"})
        e, _, r = self.pedir(q, "GET", "/api/v1/cuenta/exportacion", consulta=f"cursor={cursor}")
        self.assertEqual((e, r["code"]), (409, "conflicto"))
        self.assertEqual(self.pedir(q, "POST", "/api/v1/cuenta/exportacion", {"confirmar": False})[0], 422)
        original = exportacion_cuenta.VIDA
        exportacion_cuenta.VIDA = -1
        try:
            e, _, p = self.pedir(q, "POST", "/api/v1/cuenta/exportacion", {"confirmar": True})
            self.assertEqual(self.pedir(q, "GET", "/api/v1/cuenta/exportacion", consulta=f"cursor={p['cursor']}")[0], 409)
        finally:
            exportacion_cuenta.VIDA = original

    def test_eliminar_borra_todo_lo_suyo_y_nada_ajeno(self):
        q = self.nueva("borra-1")
        self.pedir(q, "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "Se va"})
        self.pedir(q, "PUT", "/api/v1/cuenta/privacidad", {"finalidad": "salud", "aceptada": True, "version_aviso": "v1"})
        self.assertEqual(self.pedir(q, "PUT", "/api/v1/peso/2026-12-01", {"kg": 70.0})[0], 200)
        self.pedir(q, "PUT", "/api/v1/plan/borrador/carreras/x", {"expected_version": 0, "datos": {"a": 1}})
        self.pedir(q, "PATCH", "/api/v1/cuenta", {"nombre_visible": "Se va"})
        self.pedir("A", "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "De A, se queda"})
        antes_a = self._sql_sin_rol("SELECT count(*) FROM garmin.notas WHERE user_id = :u", u=self.ids["A"])
        self.assertEqual(self.pedir(q, "POST", "/api/v1/cuenta/eliminacion", {"confirmacion": "no"}, **CLAVE)[0], 400)
        self.assertEqual(self.pedir(q, "POST", "/api/v1/cuenta/eliminacion", {"confirmacion": "ELIMINAR MI CUENTA"})[0], 422)
        e, _, r = self.pedir(q, "POST", "/api/v1/cuenta/eliminacion", {"confirmacion": "ELIMINAR MI CUENTA"}, **CLAVE)
        self.assertEqual((e, r["estado"], r["fase"]), (200, "borrando", "datos_eliminados"))
        u = self.ids[q]
        for tabla in ("notas", "pesos", "plan_borradores", "perfil_cuenta", "plan_historial"):
            self.assertEqual(self._sql_sin_rol(f"SELECT count(*) FROM garmin.{tabla} WHERE user_id = :u", u=u), [[0]], tabla)
        self.assertEqual(self._sql_sin_rol("SELECT estado FROM garmin.identidades WHERE user_id = :u", u=u), [["borrando"]])
        self.assertEqual(self._sql_sin_rol("SELECT count(*) FROM garmin.notas WHERE user_id = :u", u=self.ids["A"]), antes_a)
        # Ya no entra: ni la API ni un nuevo intento de borrar
        self.assertEqual(self.pedir(q, "GET", "/api/v1/notas")[0], 403)
        self.assertEqual(identidades.admitir(q, True)[1], "borrando")
        # Fase final (la del BFF tras el proveedor): quita la cuenta y el vínculo; idempotente
        con = connection._abrir()
        try:
            for _ in range(2):
                con.run("BEGIN")
                con.run("SET LOCAL ROLE garmin_puente")
                con.run("SELECT garmin.finalizar_supresion(:s)", s=q)
                con.run("COMMIT")
        finally:
            con.close()
        self.assertEqual(self._sql_sin_rol("SELECT count(*) FROM garmin.users WHERE id = :u", u=u), [[0]])
        self.assertEqual(identidades.admitir(q, True)[3], "suprimida", "la misma identidad no vuelve")

    def test_la_propietaria_no_se_borra_por_autoservicio(self):
        e, _, r = self.pedir("P", "POST", "/api/v1/cuenta/eliminacion", {"confirmacion": "ELIMINAR MI CUENTA"}, **CLAVE)
        self.assertEqual(e, 403, r)
        self.assertEqual(self._sql_sin_rol("SELECT estado FROM garmin.identidades WHERE user_id = :u", u=self.ids["P"]),
                         [["activo"]])

    def test_restaurar_una_copia_no_resucita_una_cuenta_suprimida(self):
        q = self.nueva("restaura-1")
        self.pedir(q, "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "Antigua"})
        u = self.ids[q]
        # «Copia» anterior: se suprime y después reaparecen sus filas como si se restaurara una copia
        self.pedir(q, "POST", "/api/v1/cuenta/eliminacion", {"confirmacion": "ELIMINAR MI CUENTA"}, **CLAVE)
        self._sql_sin_rol("UPDATE garmin.identidades SET estado = 'activo' WHERE user_id = :u", u=u)
        self._sql_sin_rol("INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (:u, '2026-12-01', 'Restaurada')", u=u)
        self.assertEqual(self._sql_sin_rol("SELECT garmin.reaplicar_supresiones()"), [[1]])
        self.assertEqual(self._sql_sin_rol("SELECT count(*) FROM garmin.users WHERE id = :u", u=u), [[0]])
        self.assertEqual(identidades.admitir(q, True)[3], "suprimida")
