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
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "backend"))

from app.domain.errors import PlanError
from app.domain.plan_formato import (CAMPOS_SEMANA, SECCIONES, TEXTOS, aplicar, clave_de, huecos_objetivo, montar,
                                     resolver)
from app.repositories.connection import (CERTIFICADO, LOOPBACK, conectar, destino, es_loopback, parametros_conexion,
                                         partes_url, url_base, usuario_actual)
from app.repositories.training_plan import cambiar, leer


def poner(seccion, clave, datos):
    cambiar(seccion, clave, datos)


def borrar(seccion, clave):
    cambiar(seccion, clave, borrar=True)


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
