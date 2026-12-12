"""El plan de entrenamiento, guardado en la base local (tabla garmin.plan, specs 0040 y 0091). Es la única fuente.

Uso:
  python backend\\app\\cli\\plan.py ver [seccion [clave]]          muestra el plan, una sección o una entrada
  python backend\\app\\cli\\plan.py poner SECCION CLAVE FICHERO    crea o cambia una entrada con el JSON de FICHERO («-» = entrada estándar)
  python backend\\app\\cli\\plan.py borrar SECCION CLAVE           borra una entrada
Secciones: dias (clave AAAA-MM-DD), semanas (n), carreras («fecha nombre»), detalle (n.º de semana), textos (parte).
Cada fila es de un usuario (spec 0057): se lee y se escribe la del usuario activo, GARMIN_USUARIO (entorno o .env)
o, si no está, el único que haya.
Antes de escribir se valida el plan entero; con errores no se escribe nada. El valor anterior queda en
garmin.plan_historial. La conexión es GARMIN_DB_URL, siempre la base local, y nunca se muestra. No hay copia: sin conexión no hay plan.
"""
import json
import sys
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.domain.errors import PlanError
from app.domain.plan_formato import clave_de
from app.repositories.training_plan import cambiar, errores_del_plan, leer


def validar_con_detalle(plan):
    """Valida el plan y enseña al usuario lo que está mal (la API no escribe este detalle)."""
    r = errores_del_plan(plan)
    for a in r.avisos:
        print(f"  AVISO  {a}")
    for e in r.errores:
        print(f"  ERROR  {e}")
    if r.errores:
        print(f"plan: {len(r.errores)} error(es)")
    return not r.errores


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
        cambiar(args[1], args[2], datos, validar=validar_con_detalle)
        print(f"Guardado: {args[1]}.{args[2]}")
    elif args[:1] == ["borrar"] and len(args) == 3:
        cambiar(args[1], args[2], borrar=True, validar=validar_con_detalle)
        print(f"Borrado del plan: {args[1]}.{args[2]}")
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
