"""Pruebas de la selección de base de `plan_bd.py` (spec 0088, T005).

Uso (desde la raíz del proyecto, con el Python del proyecto):
  python specs/0088-base-datos-local/pruebas_conexion.py           pruebas aisladas (las de CI)
  python specs/0088-base-datos-local/pruebas_conexion.py --local   además, lectura y escritura en la base local

Aisladas: un `.env` ficticio en una carpeta temporal y `pg8000` sustituido por uno falso. No leen el `.env`
real, no abren conexiones y comprueban qué variable manda, TLS solo en loopback, el destino que se informa y
que ningún error lleve la cadena ni la contraseña.

Con --local: usa la base que elige el `.env` real (o GARMIN_DB_URL del entorno), solo si es loopback; nunca
Supabase. Lee las 13 tablas del esquema `garmin`, comprueba el permiso de escritura y escribe dentro de una
transacción que se deshace: no cambia ningún dato. Solo imprime recuentos. No sincroniza Garmin.
Sale con 1 si algo no da lo esperado.
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
import plan_bd  # noqa: E402
from app.repositories import connection as conexion  # noqa: E402  (spec 0089: aquí vive ahora la conexión)

TABLAS = ("actividades", "bascula", "cargas", "comidas", "diario", "metricas", "notas", "pesos", "plan",
          "plan_historial", "roles", "users", "users_roles")
VARIABLES = ("GARMIN_DB_URL", "SUPABASE_DB_URL")
CLAVE = "Cl4ve?Sec#reta"            # ficticia, con caracteres que rompen urlsplit
CLAVE_URL = "Cl4ve%3FSec%23reta"
LOCAL = f"postgresql://postgres:{CLAVE_URL}@127.0.0.1:5432/garmin"
REMOTA = f"postgresql://postgres.x:{CLAVE_URL}@aws-0-eu.pooler.example.com:5432/postgres"
fallos = []
temporales = []


def caso(nombre, ok, detalle=""):
    print(f"  {'OK   ' if ok else 'FALLO'} {nombre}{(' — ' + detalle) if detalle and not ok else ''}")
    if not ok:
        fallos.append(nombre)


class PgFalso:
    """Sustituye a pg8000.native: guarda los argumentos o falla con un texto que lleva la contraseña."""
    ultimo = None
    fallar = False

    class Connection:
        def __init__(self, **kw):
            PgFalso.ultimo = kw
            if PgFalso.fallar:
                raise ConnectionError(f"no conecta a {kw.get('host')} con {kw.get('password')}")


def con_env(contenido, entorno=None):
    """Un .env ficticio en una carpeta temporal y el entorno sin las variables reales."""
    d = Path(tempfile.mkdtemp(prefix="pruebas-0088-"))
    temporales.append(d)
    if contenido is not None:
        (d / ".env").write_text(contenido, encoding="utf-8")
    conexion.ROOT = d
    conexion.CERTIFICADO = d / "sin-certificado.crt"
    for v in VARIABLES:
        os.environ.pop(v, None)
    os.environ.update(entorno or {})


def conectar():
    """(argumentos con los que se habría conectado, mensaje de error o None)."""
    PgFalso.ultimo = None
    try:
        plan_bd.conectar()
        return PgFalso.ultimo, None
    except plan_bd.PlanError as e:
        return PgFalso.ultimo, str(e)


def limpio(texto):
    return not texto or all(x not in texto for x in (CLAVE, CLAVE_URL, "Cl4ve", "127.0.0.1", "pooler.example.com", "mysql://"))


def aisladas():
    print("Pruebas aisladas de la selección de base (sin red y sin el .env real)")
    pg = types.ModuleType("pg8000")
    pg.native = PgFalso
    guardado = (conexion.ROOT, conexion.CERTIFICADO, {v: os.environ.get(v) for v in VARIABLES},
                sys.modules.get("pg8000"), sys.modules.get("pg8000.native"))
    sys.modules["pg8000"], sys.modules["pg8000.native"] = pg, PgFalso
    try:
        # Selección por .env (SC-001)
        con_env(f"SUPABASE_DB_URL={REMOTA}\n")
        caso("solo SUPABASE_DB_URL: Supabase", plan_bd.destino() == "Supabase")
        con_env(f"SUPABASE_DB_URL={REMOTA}\nGARMIN_DB_URL={LOCAL}\n")
        caso("GARMIN_DB_URL manda sobre SUPABASE_DB_URL", plan_bd.destino() == "local")
        kw, err = conectar()
        caso("conecta a 127.0.0.1, base garmin", err is None and kw["host"] == "127.0.0.1" and kw["database"] == "garmin",
             err or "")
        caso("contraseña con ? y # bien decodificada", bool(kw) and kw["password"] == CLAVE)
        con_env(f"GARMIN_DB_URL={REMOTA}\n", {"GARMIN_DB_URL": LOCAL})
        caso("la variable del entorno manda sobre .env", plan_bd.destino() == "local")

        # TLS solo en loopback (SC-003)
        for host in ("127.0.0.1", "localhost", "LOCALHOST", "[::1]"):
            con_env(f"GARMIN_DB_URL=postgresql://postgres:{CLAVE_URL}@{host}:5432/garmin\n")
            kw, err = conectar()
            caso(f"sin TLS en {host}", err is None and kw["ssl_context"] is None, err or "")
        for host in ("aws-0-eu.pooler.example.com", "192.168.1.10", "127.0.0.2", "localhost.example.com"):
            con_env(f"GARMIN_DB_URL=postgresql://postgres:{CLAVE_URL}@{host}:5432/garmin\n")
            with contextlib.redirect_stderr(io.StringIO()):
                kw, err = conectar()
            caso(f"con TLS en {host}", err is None and kw["ssl_context"] is not None, err or "")

        # Errores sin la cadena y sin respaldo (SC-004)
        con_env(None)
        kw, err = conectar()
        caso("sin cadena: error claro y sin conectar", kw is None and bool(err) and "GARMIN_DB_URL" in err)
        con_env(f"GARMIN_DB_URL=mysql://{CLAVE_URL}@127.0.0.1/garmin\n")
        kw, err = conectar()
        caso("cadena inválida: error sin la cadena", kw is None and bool(err) and limpio(err), err or "")
        PgFalso.fallar = True
        con_env(f"SUPABASE_DB_URL={REMOTA}\nGARMIN_DB_URL={LOCAL}\n")
        kw, err = conectar()
        caso("local inaccesible: error sin la cadena", bool(err) and "local" in err and limpio(err), err or "")
        caso("local inaccesible: no prueba Supabase como respaldo", kw["host"] == "127.0.0.1")
        con_env(f"GARMIN_DB_URL={REMOTA}\n")
        with contextlib.redirect_stderr(io.StringIO()) as aviso:
            kw, err = conectar()
        caso("remota inaccesible: error sin la cadena", bool(err) and "Supabase" in err and limpio(err), err or "")
        caso("el aviso de TLS no lleva la cadena", limpio(aviso.getvalue()))
        PgFalso.fallar = False
    finally:
        conexion.ROOT, conexion.CERTIFICADO = guardado[0], guardado[1]
        for k, v in guardado[2].items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
        for nombre, modulo in (("pg8000", guardado[3]), ("pg8000.native", guardado[4])):
            if modulo is None:
                sys.modules.pop(nombre, None)
            else:
                sys.modules[nombre] = modulo
        for d in temporales:
            shutil.rmtree(d, ignore_errors=True)


def local():
    print("Lectura y escritura en la base local (sin cambiar datos)")
    if plan_bd.destino() != "local":
        caso("la base elegida es la local", False, "GARMIN_DB_URL no apunta a loopback; no se prueba contra Supabase")
        return
    con = plan_bd.conectar()
    try:
        hay = {r[0] for r in con.run("select table_name from information_schema.tables where table_schema = 'garmin'")}
        caso("las 13 tablas del esquema garmin", set(TABLAS) <= hay, f"faltan {sorted(set(TABLAS) - hay)}")
        for t in sorted(set(TABLAS) & hay):
            n = con.run(f"select count(*) from garmin.{t}")[0][0]
            puede = con.run("select has_table_privilege(current_user, :t, 'INSERT,UPDATE,DELETE')", t=f"garmin.{t}")[0][0]
            caso(f"lee garmin.{t} ({n} filas) y puede escribir", puede is True)
        antes = con.run("select count(*) from garmin.notas")[0][0]
        con.run("begin")
        con.run("create temp table prueba_0088 (x int) on commit drop")
        con.run("insert into prueba_0088 values (1)")
        caso("escribe y lee dentro de una transacción", con.run("select count(*) from prueba_0088")[0][0] == 1)
        con.run("rollback")
        caso("no cambia ningún dato", con.run("select count(*) from garmin.notas")[0][0] == antes)
        caso("usuario activo resuelto", bool(plan_bd.usuario_actual(con)))
    finally:
        con.close()


if __name__ == "__main__":
    aisladas()
    if "--local" in sys.argv[1:]:
        local()
    print(f"conexion: {'OK' if not fallos else f'{len(fallos)} fallo(s)'}")
    sys.exit(1 if fallos else 0)
