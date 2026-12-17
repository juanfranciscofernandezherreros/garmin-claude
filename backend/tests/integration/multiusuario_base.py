"""Base de las pruebas de extremo a extremo de 0106 (no tiene pruebas propias). DATOS INVENTADOS."""
import base64
import gzip
import json
import os
from unittest import mock

from app import lambda_handler as lh
from app.config import settings as s
from app.repositories import connection, garmin_data, identidades
from backend.tests.integration.pg_efimero import USUARIO, BaseEfimera

ORIGEN = "https://panel.ejemplo.invalid"


class BaseMultiusuario(BaseEfimera):
    """Cuentas P (propietaria), A y B (ordinarias) y la API de Lambda real sobre la base desechable."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        sql = cls._sql_sin_rol
        sql("UPDATE garmin.admision_cuenta SET interruptor = true")
        sql("INSERT INTO garmin.users_roles SELECT u.id, r.id FROM garmin.users u, garmin.roles r "
            "WHERE u.username = :n AND r.name IN ('ROLE_OWNER', 'ROLE_USER')", n=USUARIO)
        p = sql("SELECT id FROM garmin.users WHERE username = :n", n=USUARIO)[0][0]
        sql("INSERT INTO garmin.identidades (user_id, auth_subject) VALUES (:u, 'sujeto-P')", u=p)
        cls.ids = {"P": p, "A": identidades.admitir("sujeto-A", True)[0], "B": identidades.admitir("sujeto-B", True)[0]}
        sql("UPDATE garmin.admision_cuenta SET interruptor = false")
        # Operaciones públicas abiertas con evidencia de coste vigente (sintética): si no, las cuentas ordinarias no entran
        sql("UPDATE garmin.admision_cuenta SET limites = limites || CAST(:l AS JSONB)",
            l='{"operaciones_publicas": true, "evidencia_hasta": "2999-01-01T00:00:00Z"}')
        entorno = mock.patch.dict(os.environ, {s.MODO_API: "lambda", s.ORIGEN_API: ORIGEN})
        entorno.start()
        cls.addClassCleanup(entorno.stop)
        from app.main import crear_app
        cls.app = crear_app()
        connection.iniciar_conjunto(maximo=2)
        cls.addClassCleanup(connection.cerrar_conjunto)

    @classmethod
    def _sql_sin_rol(cls, consulta, **p):
        con = connection._abrir()
        try:
            return con.run(consulta, **p)
        finally:
            con.close()

    def setUp(self):
        garmin_data.olvidar_actividades()
        self.app.state.cache.olvidar()

    def pedir(self, quien, metodo, ruta, cuerpo=None, consulta="", rol=None, **cabeceras):
        base = {"x-notas": "1", "content-type": "application/json", **cabeceras}
        if metodo != "GET":
            base["origin"] = ORIGEN
        evento = {"method": metodo, "path": ruta, "query": consulta, "headers": base,
                  "body": None if cuerpo is None else base64.b64encode(json.dumps(cuerpo).encode()).decode(),
                  "version": 2, "origen": "web", "request_id": "0123456789abcdef",
                  "identidad": {"user_id": self.ids[quien], "rol": rol or ("propietario" if quien == "P" else "usuario")}}
        r = lh.atender(self.app, evento)
        crudo = base64.b64decode(r["body"])
        if r["headers"].get("content-encoding") == "gzip":
            crudo = gzip.decompress(crudo)
        return r["statusCode"], r["headers"], (json.loads(crudo) if crudo else None)
