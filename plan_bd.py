"""El plan de entrenamiento, guardado en Supabase (tabla garmin.plan, spec 0040). Es la única fuente.

Uso:
  python plan_bd.py ver [seccion [clave]]          muestra el plan, una sección o una entrada
  python plan_bd.py poner SECCION CLAVE FICHERO    crea o cambia una entrada con el JSON de FICHERO («-» = entrada estándar)
  python plan_bd.py borrar SECCION CLAVE           borra una entrada
Secciones: dias (clave AAAA-MM-DD), semanas (n), carreras («fecha nombre»), detalle (n.º de semana), textos (parte).
Cada fila es de un usuario (spec 0057): se lee y se escribe la del usuario activo, GARMIN_USUARIO (entorno o .env)
o, si no está, el único que haya.
Antes de escribir se valida el plan entero; con errores no se escribe nada. El valor anterior queda en
garmin.plan_historial. La conexión sale de GARMIN_DB_URL o, si no está, de SUPABASE_DB_URL (entorno o .env; spec 0088) y nunca se muestra.
Puede ser Supabase o el PostgreSQL local: sin TLS solo para localhost, 127.0.0.1 y ::1.
No hay copia local (spec 0041): sin conexión no hay plan.
"""
import json
import os
import re
import ssl
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).parent
CERTIFICADO = ROOT / "certs" / "supabase-ca.crt"

# Forma del plan. comprobar.py docs y docs/generar.py la usan para no depender de la red.
SECCIONES = ("carreras", "semanas", "detalle", "dias", "textos")
TEXTOS = ("fuerza_casa", "gimnasio", "carreras", "zara_km", "sesiones", "ritmos", "ritmos_nota", "claves", "frases",
          "objetivo", "bloques", "semana_tipo", "sin_deficit", "articulos")
CAMPOS_SEMANA = ("n", "lunes", "fase", "km", "larga", "clave", "cuestas", "carrera")


class PlanError(Exception):
    """Fallo que se puede enseñar al usuario: el mensaje nunca lleva la cadena de conexión."""


def _variable(nombre):
    if os.environ.get(nombre):
        return os.environ[nombre].strip()
    env = ROOT / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8-sig").splitlines():
            if linea.strip().startswith(nombre + "="):
                return linea.split("=", 1)[1].strip().strip('"')
    return ""


def partes_url(url):
    """Separa la cadena de conexión. No usa urlsplit: una contraseña con «#», «/» o «?» lo rompe."""
    m = re.fullmatch(r"postgres(?:ql)?://([^:@/]+):(.*)@(\[[^\]@/]+\]|[^@/:?\[\]]+)(?::(\d+))?(?:/([^?]*))?(?:\?.*)?", url)
    if not m:
        raise PlanError("la cadena de la base no tiene la forma postgresql://usuario:contraseña@host:puerto/base")
    usuario, clave, host, puerto, base = m.groups()
    return {"user": unquote(usuario), "password": unquote(clave), "host": host.strip("[]"),
            "port": int(puerto or 5432), "database": base or "postgres"}


def _contexto_tls():
    if CERTIFICADO.exists():
        return ssl.create_default_context(cafile=str(CERTIFICADO))
    # Sin el certificado de Supabase la conexión va cifrada, pero no se comprueba quién está al otro lado
    # (lo mismo que psql sin sslmode=verify-full). Se avisa para que no pase inadvertido.
    if not getattr(_contexto_tls, "avisado", False):
        _contexto_tls.avisado = True
        print(f"Aviso: sin {CERTIFICADO.relative_to(ROOT).as_posix()} la conexión va cifrada pero sin verificar "
              "el certificado del servidor.", file=sys.stderr)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


LOOPBACK = ("localhost", "127.0.0.1", "::1")


def url_base():
    """La cadena de la base elegida en .env (spec 0088): GARMIN_DB_URL manda; si no está, SUPABASE_DB_URL."""
    return _variable("GARMIN_DB_URL") or _variable("SUPABASE_DB_URL")


def es_loopback(host):
    return host.strip("[]").lower() in LOOPBACK


def destino():
    """«local» o «Supabase», para los mensajes. Nunca lleva la cadena."""
    url = url_base()
    try:
        return "local" if url and es_loopback(partes_url(url)["host"]) else "Supabase"
    except PlanError:
        return "Supabase"


def parametros_conexion(url):
    """Los argumentos de pg8000 para la cadena: TLS siempre, salvo en loopback (spec 0088)."""
    datos = partes_url(url)
    datos["ssl_context"] = None if es_loopback(datos["host"]) else _contexto_tls()
    return datos


def conectar():
    url = url_base()
    if not url:
        raise PlanError("falta GARMIN_DB_URL (o SUPABASE_DB_URL) en .env")
    datos = parametros_conexion(url)
    sitio = "la base local" if datos["ssl_context"] is None else "Supabase"
    try:
        import pg8000.native
        return pg8000.native.Connection(timeout=20, **datos)
    except Exception as e:  # el texto de la excepción no se muestra: puede llevar datos de la conexión
        raise PlanError(f"no se puede conectar con {sitio} ({type(e).__name__})") from None


def usuario_actual(con):
    """El id del usuario activo (spec 0057). Todavía no hay inicio de sesión: es GARMIN_USUARIO o, si no está,
    el único usuario que haya. Cuando haya login, solo cambia esta función."""
    nombre = _variable("GARMIN_USUARIO")
    try:
        if nombre:
            filas = con.run("SELECT id FROM garmin.users WHERE username = :n", n=nombre)
        else:
            filas = con.run("SELECT id FROM garmin.users ORDER BY id LIMIT 2")
    except Exception as e:
        raise PlanError(f"no se puede leer el usuario ({type(e).__name__}); ¿falta aplicar db/0057_usuarios.sql?") from None
    if not filas:
        raise PlanError("GARMIN_USUARIO no es ningún usuario de Supabase" if nombre else "no hay ningún usuario en Supabase")
    if len(filas) > 1:
        raise PlanError("hay varios usuarios: indica cuál con GARMIN_USUARIO en .env")
    return filas[0][0]


def montar(filas):
    """Filas (seccion, clave, datos) → el plan con su forma de siempre."""
    por = {}
    for seccion, clave, datos in filas:
        por.setdefault(seccion, {})[clave] = datos
    falta = [s for s in SECCIONES if s not in por]
    if falta:
        raise PlanError(f"al plan de Supabase le falta: {', '.join(falta)}")
    plan = {"_info": por["_info"][""]} if "_info" in por else {}
    plan["carreras"] = sorted(por["carreras"].values(), key=lambda r: (r.get("fecha", ""), r.get("nombre", "")))
    plan["semanas"] = sorted(por["semanas"].values(), key=lambda w: w.get("n", 0))
    plan["detalle"] = {k: por["detalle"][k] for k in sorted(por["detalle"], key=lambda k: (len(k), k))}
    plan["dias"] = {k: por["dias"][k] for k in sorted(por["dias"])}
    plan["textos"] = dict(por["textos"])
    return plan


def _leer_remoto(con, usuario):
    return montar(con.run("SELECT seccion, clave, datos FROM garmin.plan WHERE user_id = :u", u=usuario))


def huecos_objetivo(objetivo):
    """Los huecos del objetivo (spec 0063): se pueden escribir en cualquier texto del plan."""
    h, m = (int(x) for x in objetivo["media"].split(":"))
    ritmo = round((h * 3600 + m * 60) / 21.0975)
    meta = float(objetivo["peso_kg"])
    return {"{objetivo_media}": objetivo["media"], "{ritmo_media}": f"{ritmo // 60}:{ritmo % 60:02d}",
            "{peso_meta}": f"{meta:g}".replace(".", ","), "{peso_limite}": str(-int(-meta // 1))}


def resolver(plan):
    """El plan con los huecos del objetivo ya rellenados: lo que ven el dashboard, el entrenador y las apps."""
    huecos = huecos_objetivo(plan["textos"]["objetivo"])

    def rellenar(v):
        if isinstance(v, str):
            for k, x in huecos.items():
                v = v.replace(k, x)
            return v
        if isinstance(v, list):
            return [rellenar(x) for x in v]
        if isinstance(v, dict):
            return {k: rellenar(x) for k, x in v.items()}
        return v

    return rellenar(plan)


def leer():
    """El plan de Supabase."""
    con = conectar()
    try:
        return _leer_remoto(con, usuario_actual(con))
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se puede leer el plan ({type(e).__name__})") from None
    finally:
        con.close()


def clave_de(seccion, datos):
    """La clave que corresponde a los datos, en las secciones que la llevan dentro."""
    if not isinstance(datos, dict):
        return None
    if seccion == "semanas":
        return str(datos.get("n"))
    if seccion == "carreras":
        return f"{datos.get('fecha')} {datos.get('nombre')}"
    return None


def aplicar(plan, seccion, clave, datos=None, borrar=False):
    """Devuelve una copia del plan con el cambio aplicado (sin escribir nada)."""
    if seccion not in SECCIONES:
        raise PlanError(f"sección desconocida «{seccion}» (válidas: {', '.join(SECCIONES)})")
    nuevo = json.loads(json.dumps(plan))
    if seccion in ("semanas", "carreras"):
        lista = nuevo[seccion]
        indice = next((i for i, x in enumerate(lista) if clave_de(seccion, x) == clave), None)
        if borrar:
            if indice is None:
                raise PlanError(f"no existe {seccion}.{clave}")
            del lista[indice]
            return nuevo
        if clave_de(seccion, datos) != clave:
            raise PlanError(f"la clave «{clave}» no coincide con los datos («{clave_de(seccion, datos)}»)")
        if indice is None:
            lista.append(datos)
        else:
            lista[indice] = datos
        orden = (lambda w: w.get("n", 0)) if seccion == "semanas" else (lambda r: (r.get("fecha", ""), r.get("nombre", "")))
        lista.sort(key=orden)
    elif borrar:
        if clave not in nuevo[seccion]:
            raise PlanError(f"no existe {seccion}.{clave}")
        del nuevo[seccion][clave]
    else:
        nuevo[seccion][clave] = datos
    return nuevo


def _cambiar(seccion, clave, datos=None, borrar=False):
    from comprobar import plan as validar
    con = conectar()
    try:
        usuario = usuario_actual(con)
        # Bloqueo hasta el COMMIT: dos cambios a la vez no pueden validarse sobre un plan que ya no existe
        con.run("BEGIN")
        con.run("LOCK TABLE garmin.plan IN EXCLUSIVE MODE")
        nuevo = aplicar(_leer_remoto(con, usuario), seccion, clave, datos, borrar)
        if validar(datos=nuevo):
            con.run("ROLLBACK")
            raise PlanError("el cambio deja el plan con errores de formato: no se ha escrito nada")
        if borrar:
            con.run("DELETE FROM garmin.plan WHERE user_id = :u AND seccion = :s AND clave = :c",
                    u=usuario, s=seccion, c=clave)
        else:
            con.run("INSERT INTO garmin.plan (user_id, seccion, clave, datos) VALUES (:u, :s, :c, CAST(:d AS jsonb)) "
                    "ON CONFLICT (user_id, seccion, clave) DO UPDATE SET datos = EXCLUDED.datos, actualizado = now() "
                    "WHERE garmin.plan.datos IS DISTINCT FROM EXCLUDED.datos",
                    u=usuario, s=seccion, c=clave, d=json.dumps(datos, ensure_ascii=False))
        con.run("COMMIT")
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se ha podido guardar ({type(e).__name__}): no se ha escrito nada") from None
    finally:
        con.close()  # cerrar sin COMMIT deshace la transacción


def poner(seccion, clave, datos):
    _cambiar(seccion, clave, datos)


def borrar(seccion, clave):
    _cambiar(seccion, clave, borrar=True)


def main(args):
    if args[:1] == ["ver"] and len(args) <= 3:
        valor = leer()
        if len(args) > 1:
            valor = valor.get(args[1])
        if len(args) > 2 and valor is not None:
            valor = (next((x for x in valor if clave_de(args[1], x) == args[2]), None)
                     if isinstance(valor, list) else valor.get(args[2]))
        if valor is None:
            raise PlanError("no existe esa sección o esa clave")
        print(json.dumps(valor, ensure_ascii=False, indent=1))
    elif args[:1] == ["poner"] and len(args) == 4:
        texto = sys.stdin.read() if args[3] == "-" else Path(args[3]).read_text(encoding="utf-8-sig")
        try:
            datos = json.loads(texto)
        except json.JSONDecodeError as e:
            raise PlanError(f"el JSON no es válido: {e.msg} (línea {e.lineno}, columna {e.colno})") from None
        poner(args[1], args[2], datos)
        print(f"Guardado en Supabase: {args[1]}.{args[2]}")
    elif args[:1] == ["borrar"] and len(args) == 3:
        borrar(args[1], args[2])
        print(f"Borrado de Supabase: {args[1]}.{args[2]}")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdin, sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except PlanError as e:
        sys.exit(f"Error: {e}")
