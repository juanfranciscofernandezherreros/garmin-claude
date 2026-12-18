"""API personal de Garmin Connect (spec 0107): la clave personal del propietario, solo lectura y solo sus datos.

La clave se cambia por un token (JWT de 24 h, sin token de refresco) que vive solo en memoria. Ni la clave ni el token
ni el texto de las respuestas de Garmin aparecen en registros, errores ni respuestas de la API: los errores llevan solo
el código HTTP. Sin dependencias nuevas (urllib). Endpoints y parámetros, según la documentación de Garmin y su
cliente oficial de ejemplo (research.md).
"""
import base64
import contextvars
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

from app.repositories.connection import _variable

BASE = "https://personal.connectapi.garmin.com"
RUTA_TOKEN = "/personalapitoken-service/personal-api/personal-api-key/token"
VARIABLE_CLAVE = "GARMIN_PERSONAL_API_KEY"
VARIABLE_CADUCA = "GARMIN_PERSONAL_API_KEY_CADUCA"
ENLACE_CLAVE = "https://connect.garmin.com/app/settings/personalApiToken"
SEGUNDOS = 30
# En la Lambda, el puente pasa la clave y su caducidad solo en las rutas que la admiten (lambda_handler); en el PC,
# vacía: se lee .env. Se restablece al terminar la petición.
CLAVE_PERSONAL = contextvars.ContextVar("clave_personal_garmin", default=None)
MARGEN = 3600  # se pide otro token si al actual le queda menos de una hora


class ErrorPersonal(Exception):
    """Base: el mensaje es fijo y nunca lleva la clave, el token ni la respuesta de Garmin."""


class SinClave(ErrorPersonal):
    def __init__(self):
        super().__init__(f"Falta {VARIABLE_CLAVE} en la configuración.")


class ClaveRechazada(ErrorPersonal):
    def __init__(self, codigo=None):
        self.codigo = codigo
        super().__init__("Garmin rechaza la clave personal: puede haber caducado o haberse borrado.")


class Limitado(ErrorPersonal):
    def __init__(self):
        self.codigo = 429
        super().__init__("Garmin ha limitado el acceso a la API personal. Espera antes de volver a intentarlo.")


class FalloPersonal(ErrorPersonal):
    def __init__(self, codigo=None):
        self.codigo = codigo
        texto = f" (HTTP {codigo})" if codigo else ""
        super().__init__(f"La API personal de Garmin no ha respondido bien{texto}.")


def clave_configurada(entorno=None):
    """La clave de la petición (nube), del entorno o de .env, o "" si no hay. Nunca se registra ni se muestra."""
    pasada = CLAVE_PERSONAL.get()
    if pasada and entorno is None:
        return pasada[0]
    if entorno is not None:
        return (entorno.get(VARIABLE_CLAVE) or "").strip()
    return _variable(VARIABLE_CLAVE)


def caducidad_configurada(entorno=None):
    """La fecha de caducidad que pone el propietario (AAAA-MM-DD), o None si falta o no es una fecha."""
    pasada = CLAVE_PERSONAL.get()
    if pasada and entorno is None:
        entorno = {VARIABLE_CADUCA: pasada[1] or ""}
    valor = (entorno.get(VARIABLE_CADUCA) or "") if entorno is not None else _variable(VARIABLE_CADUCA)
    try:
        return date.fromisoformat(valor.strip()) if valor and valor.strip() else None
    except ValueError:
        return None


def _caduca_jwt(token):
    """El «exp» del JWT (segundos desde 1970), sin verificar la firma; 24 h si no se puede leer."""
    try:
        cuerpo = token.split(".")[1]
        return float(json.loads(base64.urlsafe_b64decode(cuerpo + "=" * (-len(cuerpo) % 4)))["exp"])
    except (IndexError, KeyError, TypeError, ValueError):
        return time.time() + 24 * 3600


def _abrir(peticion, segundos):
    """(código, cuerpo en bytes). Separado para poder sustituirlo en las pruebas."""
    try:
        with urllib.request.urlopen(peticion, timeout=segundos) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""  # el cuerpo de un error no se lee: puede llevar datos
    except (urllib.error.URLError, TimeoutError, OSError):
        raise FalloPersonal() from None


class ClientePersonal:
    """Peticiones GET a la API personal con un token en memoria; renueva el token una vez ante un 401."""

    def __init__(self, clave, abrir=_abrir, reloj=time.time, base=BASE):
        if not clave:
            raise SinClave()
        self.__clave = clave
        self._abrir, self._reloj, self._base = abrir, reloj, base.rstrip("/")
        self.__token, self._caduca = None, 0.0

    def __repr__(self):  # nunca enseña la clave ni el token
        return f"{type(self).__name__}(base={self._base!r})"

    def _token(self, renovar=False):
        if self.__token and not renovar and self._caduca - self._reloj() > MARGEN:
            return self.__token
        peticion = urllib.request.Request(self._base + RUTA_TOKEN, method="POST", data=b"",
                                          headers={"Accept": "*/*", "Authorization": f"ApiKey {self.__clave}"})
        codigo, cuerpo = self._abrir(peticion, SEGUNDOS)
        if codigo in (401, 403):
            raise ClaveRechazada(codigo)
        if codigo == 429:
            raise Limitado()
        if codigo != 200 or not cuerpo.strip():
            raise FalloPersonal(codigo)
        self.__token = cuerpo.decode("utf-8", "replace").strip()
        self._caduca = _caduca_jwt(self.__token)
        return self.__token

    def get(self, ruta, params=None, crudo=False):
        """JSON decodificado (o bytes con crudo=True), None si viene vacío."""
        url = self._base + ruta + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
        for intento in (0, 1):
            peticion = urllib.request.Request(url, headers={
                "Accept": "*/*" if crudo else "application/json",
                "Authorization": f"Bearer {self._token(renovar=intento == 1)}"})
            codigo, cuerpo = self._abrir(peticion, SEGUNDOS)
            if codigo == 401 and intento == 0:
                continue  # token caducado: se pide otro una sola vez
            if codigo in (401, 403):
                raise ClaveRechazada(codigo)
            if codigo == 429:
                raise Limitado()
            if codigo == 204 or (codigo == 200 and not cuerpo):
                return None
            if codigo != 200:
                raise FalloPersonal(codigo)
            if crudo:
                return cuerpo
            try:
                return json.loads(cuerpo)
            except ValueError:
                raise FalloPersonal(codigo) from None
        raise FalloPersonal(401)

    # Endpoints de la API personal (research.md). Las fechas, AAAA-MM-DD.
    def actividades(self, desde, hasta, inicio=0, limite=100):
        return self.get("/activitylist-service/activities/search/activities",
                        {"start": inicio, "limit": limite, "startDate": desde, "endDate": hasta})

    def actividad(self, i):
        return self.get(f"/activity-service/activity/{int(i)}")

    def sueno(self, dia):
        return self.get("/sleep-service/sleep/dailySleep", {"date": dia})

    def vfc(self, dia):
        return self.get(f"/hrv-service/hrv/{dia}")

    def pulso(self, dia):
        return self.get("/wellness-service/wellness/dailyHeartRate", {"date": dia})

    def estres(self, desde, hasta):
        return self.get(f"/usersummary-service/stats/stress/daily/{desde}/{hasta}")

    def pasos(self, desde, hasta):
        return self.get(f"/usersummary-service/stats/steps/daily/{desde}/{hasta}")

    def body_battery(self, desde, hasta):
        return self.get("/wellness-service/wellness/bodyBattery/reports/daily", {"startDate": desde, "endDate": hasta})

    def resumen_diario(self, desde, hasta):
        return self.get("/usersummary-service/v2/dailysummaries", {"startDate": desde, "endDate": hasta})

    def peso(self, desde, hasta):
        return self.get(f"/weight-service/weight/range/{desde}/{hasta}")

    def vo2max(self, desde, hasta):
        return self.get(f"/metrics-service/metrics/maxmet/daily/{desde}/{hasta}")


# Lo que mide «formas» (T005): nombre → función(cliente, día, desde, hasta, id de actividad)
MUESTRAS = {
    "actividades": lambda c, d, a, b, i: c.actividades(a, b, limite=5),
    "actividad": lambda c, d, a, b, i: c.actividad(i) if i else None,
    "sueno": lambda c, d, a, b, i: c.sueno(d),
    "vfc": lambda c, d, a, b, i: c.vfc(d),
    "pulso": lambda c, d, a, b, i: c.pulso(d),
    "estres": lambda c, d, a, b, i: c.estres(a, b),
    "pasos": lambda c, d, a, b, i: c.pasos(a, b),
    "body_battery": lambda c, d, a, b, i: c.body_battery(a, b),
    "resumen_diario": lambda c, d, a, b, i: c.resumen_diario(a, b),
    "peso": lambda c, d, a, b, i: c.peso(a, b),
    "vo2max": lambda c, d, a, b, i: c.vo2max(a, b),
}


def forma(valor, profundidad=0):
    """Solo la estructura: nombres de campos y tipos, nunca valores. Las listas, por su primer elemento."""
    if profundidad > 6:
        return "…"
    if isinstance(valor, dict):
        return {k: forma(v, profundidad + 1) for k, v in sorted(valor.items())}
    if isinstance(valor, list):
        return [forma(valor[0], profundidad + 1)] if valor else []
    if valor is None:
        return "null"
    return type(valor).__name__
