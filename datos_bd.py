"""Los datos de Garmin en Supabase, esquema `garmin` (spec 0041). Es la única puerta a esas tablas.

Pesajes a mano (mandan sobre los de Garmin del mismo día):
  python datos_bd.py pesos                    lista los apuntados a mano
  python datos_bd.py peso AAAA-MM-DD KG       apunta o corrige uno
  python datos_bd.py quitar-peso AAAA-MM-DD   lo borra
  python datos_bd.py usuario                  dice de quién son los datos y sus roles
Todo se lee y se escribe solo para el usuario activo (spec 0057, plan_bd.usuario_actual).
La conexión es la de plan_bd.py (SUPABASE_DB_URL). No hay copia local: sin conexión no hay datos.
"""
import json
import logging
import sys
from datetime import date

from plan_bd import PlanError, conectar, usuario_actual

ErrorBD = PlanError  # mismos mensajes sin la cadena de conexión
log = logging.getLogger("bd")

DIARIOS = ("stats", "sleep", "hrv", "heart_rate", "stress", "body_battery",
           "spo2", "respiration", "steps", "training_readiness")
METRICAS = ("lactato", "vo2max", "predicciones", "perfil", "dispositivos", "composicion",
            "material", "estado_entrenamiento", "equilibrio_carga")


def _j(valor):
    return None if valor is None else json.dumps(valor, ensure_ascii=False)


class BD:
    """Conexión que se rehace una vez si se ha caído (las descargas largas pueden dejarla inactiva)."""

    def __init__(self):
        self.con = conectar()
        try:
            self.usuario = usuario_actual(self.con)
        except Exception:
            self.cerrar()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.cerrar()

    def cerrar(self):
        try:
            self.con.close()
        except Exception:
            pass

    def _viva(self):
        try:
            self.con.run("SELECT 1")
            return True
        except Exception:
            return False

    def run(self, sql, **parametros):
        try:
            return self.con.run(sql, **parametros)
        except Exception:
            if self._viva():
                raise  # el fallo es de este registro, no de la conexión
            self.cerrar()
            self.con = conectar()  # si no se puede, ErrorBD para todo
            return self.con.run(sql, **parametros)

    # ------------------------------------------------------------------ escritura (siempre upsert)
    def guardar_diario(self, fecha, tipo, datos):
        self.run("INSERT INTO garmin.diario (user_id, fecha, tipo, datos) VALUES (:u, CAST(:f AS DATE), :t, CAST(:d AS JSONB)) "
                 "ON CONFLICT (user_id, fecha, tipo) DO UPDATE SET datos = EXCLUDED.datos, actualizado = now()",
                 u=self.usuario, f=fecha, t=tipo, d=_j(datos))

    def guardar_actividad(self, a, detalle=None):
        """El detalle que ya hubiera se conserva si no se pasa otro."""
        filas = self.run(
            "INSERT INTO garmin.actividades (user_id, id, inicio, tipo, nombre, distancia_m, duracion_s, fc_media, calorias, datos, detalle) "
            "VALUES (:u, :id, CAST(:inicio AS TIMESTAMP), :tipo, :nombre, :dist, :dur, :fc, :cal, CAST(:datos AS JSONB), CAST(:detalle AS JSONB)) "
            "ON CONFLICT (id) DO UPDATE SET inicio=EXCLUDED.inicio, tipo=EXCLUDED.tipo, nombre=EXCLUDED.nombre, "
            "distancia_m=EXCLUDED.distancia_m, duracion_s=EXCLUDED.duracion_s, fc_media=EXCLUDED.fc_media, "
            "calorias=EXCLUDED.calorias, datos=EXCLUDED.datos, "
            "detalle=COALESCE(EXCLUDED.detalle, garmin.actividades.detalle), actualizado=now() "
            "WHERE garmin.actividades.user_id = EXCLUDED.user_id RETURNING 1",
            u=self.usuario, id=a["activityId"], inicio=a.get("startTimeLocal"), tipo=(a.get("activityType") or {}).get("typeKey"),
            nombre=a.get("activityName"), dist=a.get("distance"), dur=a.get("duration"), fc=a.get("averageHR"),
            cal=a.get("calories"), datos=_j(a), detalle=_j(detalle))
        if not filas:
            raise ValueError("esa actividad es de otro usuario: no se ha tocado")

    def guardar_detalle(self, actividad_id, detalle, quitar=None):
        """Añade o sustituye los apartados que se pasan; el resto del detalle se conserva (spec 0051).
        `quitar` es el nombre de un apartado que deja de tener sentido."""
        self.run("UPDATE garmin.actividades SET detalle = (COALESCE(detalle, CAST('{}' AS JSONB)) || CAST(:d AS JSONB)) "
                 "- CAST(:q AS TEXT), actualizado = now() WHERE user_id = :u AND id = :id",
                 u=self.usuario, id=actividad_id, d=_j(detalle), q=quitar or "")

    def borrar_actividad(self, actividad_id):
        """Solo para las borradas en Garmin y solo si se pide (garmin_sync.py --borrar-eliminadas)."""
        self.run("DELETE FROM garmin.actividades WHERE user_id = :u AND id = :id", u=self.usuario, id=actividad_id)

    def guardar_metrica(self, nombre, datos):
        self.run("INSERT INTO garmin.metricas (user_id, nombre, datos) VALUES (:u, :n, CAST(:d AS JSONB)) "
                 "ON CONFLICT (user_id, nombre) DO UPDATE SET datos = EXCLUDED.datos, actualizado = now()",
                 u=self.usuario, n=nombre, d=_j(datos))

    def guardar_composicion(self, composicion):
        """La respuesta completa de Garmin y, de ella, los pesos. Dentro del periodo que cubre la respuesta
        manda Garmin (un pesaje borrado allí desaparece); lo anterior se conserva."""
        self.guardar_metrica("composicion", composicion)
        pesos = pesos_de(composicion)
        desde = composicion.get("startDate")
        self.run("BEGIN")
        try:
            if desde:
                self.con.run("DELETE FROM garmin.pesos WHERE user_id = :u AND origen = 'garmin' AND fecha >= CAST(:f AS DATE)",
                             u=self.usuario, f=desde)
            for fecha, kg in pesos.items():
                self.con.run("INSERT INTO garmin.pesos (user_id, fecha, origen, kg) VALUES (:u, CAST(:f AS DATE), 'garmin', :kg) "
                             "ON CONFLICT (user_id, fecha, origen) DO UPDATE SET kg = EXCLUDED.kg, actualizado = now()",
                             u=self.usuario, f=fecha, kg=kg)
            self.con.run("COMMIT")
        except Exception:
            self.con.run("ROLLBACK")
            raise

    def poner_peso(self, fecha, kg):
        self.run("INSERT INTO garmin.pesos (user_id, fecha, origen, kg) VALUES (:u, CAST(:f AS DATE), 'manual', :kg) "
                 "ON CONFLICT (user_id, fecha, origen) DO UPDATE SET kg = EXCLUDED.kg, actualizado = now()",
                 u=self.usuario, f=fecha, kg=kg)

    def quitar_peso(self, fecha):
        return bool(self.run("DELETE FROM garmin.pesos WHERE user_id = :u AND origen = 'manual' AND fecha = CAST(:f AS DATE) "
                             "RETURNING 1", u=self.usuario, f=fecha))

    def pesos_manuales(self):
        return self.run("SELECT fecha, kg FROM garmin.pesos WHERE user_id = :u AND origen = 'manual' ORDER BY fecha", u=self.usuario)

    def registrar_carga(self, filas, segundos):
        self.run("INSERT INTO garmin.cargas (user_id, filas, segundos) VALUES (:u, CAST(:f AS JSONB), :s)",
                 u=self.usuario, f=_j(filas), s=round(segundos, 2))

    # ------------------------------------------------------------------ lectura
    def ultimo_dia(self):
        """Último día con estadísticas guardadas, o None."""
        return self.run("SELECT max(fecha) FROM garmin.diario WHERE user_id = :u AND tipo = 'stats'", u=self.usuario)[0][0]

    def dias_guardados(self, tipo):
        return {f.isoformat() for (f,) in self.run("SELECT fecha FROM garmin.diario WHERE user_id = :u AND tipo = :t",
                                                   u=self.usuario, t=tipo)}

    def ids_actividades(self):
        return {i for (i,) in self.run("SELECT id FROM garmin.actividades WHERE user_id = :u", u=self.usuario)}

    def actividades_desde(self, fecha):
        """{id: (día, datos)} de las actividades que empiezan ese día o después."""
        return {i: (dia.isoformat(), datos) for i, dia, datos in self.run(
            "SELECT id, CAST(inicio AS DATE), datos FROM garmin.actividades "
            "WHERE user_id = :u AND inicio >= CAST(:f AS DATE)", u=self.usuario, f=fecha)}

    def claves_detalle(self):
        """(id, tipo, apartados que ya tiene su detalle) de cada actividad, de la más antigua a la más nueva."""
        return [(i, t or "", set(claves or [])) for i, t, claves in self.run(
            "SELECT id, tipo, CASE WHEN jsonb_typeof(detalle) = 'object' THEN ARRAY(SELECT jsonb_object_keys(detalle)) END "
            "FROM garmin.actividades WHERE user_id = :u ORDER BY inicio", u=self.usuario)]


def pesos_de(composicion):
    """{fecha: kg} de la respuesta de composición corporal; si un día hay varios, queda el último."""
    return {x["calendarDate"]: round(x["weight"] / 1000, 1)
            for x in (composicion or {}).get("dateWeightList") or [] if x.get("weight")}


def leer_todo():
    """Todo lo que necesita el generador, pidiendo cada tabla de una vez."""
    con = conectar()
    try:
        # Una sola foto de las tablas aunque haya una sincronización a la vez
        con.run("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        usuario = usuario_actual(con)
        filas = con.run("SELECT datos, detalle FROM garmin.actividades WHERE user_id = :u ORDER BY id", u=usuario)
        diario = {t: {} for t in DIARIOS}
        for tipo, fecha, datos in con.run("SELECT tipo, fecha, datos FROM garmin.diario WHERE user_id = :u ORDER BY fecha", u=usuario):
            diario.setdefault(tipo, {})[fecha.isoformat()] = datos
        metricas = dict(con.run("SELECT nombre, datos FROM garmin.metricas WHERE user_id = :u", u=usuario))
        pesos = {"garmin": {}, "manual": {}}
        for fecha, origen, kg in con.run("SELECT fecha, origen, kg FROM garmin.pesos WHERE user_id = :u ORDER BY fecha", u=usuario):
            pesos[origen][fecha.isoformat()] = float(kg)
        sync = con.run("SELECT max(fecha) FROM garmin.cargas WHERE user_id = :u", u=usuario)[0][0]
        con.run("COMMIT")
    except ErrorBD:
        raise
    except Exception as e:
        raise ErrorBD(f"no se pueden leer los datos de Supabase ({type(e).__name__})") from None
    finally:
        con.close()
    return {"actividades": [d for d, _ in filas], "detalles": {d["activityId"]: det for d, det in filas if det is not None},
            "diario": diario, "metricas": metricas, "pesos": pesos, "sync": sync}


def main(args):
    if args == ["pesos"]:
        with BD() as bd:
            filas = bd.pesos_manuales()
        for fecha, kg in filas:
            print(fecha, kg)
        print(f"{len(filas)} pesajes a mano")
    elif args == ["usuario"]:
        with BD() as bd:
            filas = bd.run("SELECT u.username, r.name FROM garmin.users u LEFT JOIN garmin.users_roles ur ON ur.user_id = u.id "
                           "LEFT JOIN garmin.roles r ON r.id = ur.role_id WHERE u.id = :u ORDER BY r.name", u=bd.usuario)
        print(filas[0][0], "·", ", ".join(r for _, r in filas if r) or "sin roles")
    elif args[:1] == ["peso"] and len(args) == 3:
        try:
            fecha, kg = date.fromisoformat(args[1]).isoformat(), round(float(args[2].replace(",", ".")), 1)
        except ValueError:
            raise ErrorBD("usa: peso AAAA-MM-DD KG (por ejemplo, peso 2026-01-15 70,5)") from None
        if not 30 <= kg <= 250 or fecha > date.today().isoformat():
            raise ErrorBD("peso fuera de rango o fecha futura: no se ha guardado")
        with BD() as bd:
            bd.poner_peso(fecha, kg)
        print(f"Guardado el pesaje del {fecha}")
    elif args[:1] == ["quitar-peso"] and len(args) == 2:
        with BD() as bd:
            borrado = bd.quitar_peso(args[1])
        print("Borrado" if borrado else "No había ningún pesaje a mano ese día")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except ErrorBD as e:
        sys.exit(f"Error: {e}")
