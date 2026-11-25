"""Carga los datos descargados de Garmin (data/) en la base de datos PostgreSQL del proyecto (spec 0031).

Idempotente: usa INSERT ... ON CONFLICT DO UPDATE, así que repetirla no duplica nada.
Uso:
  python cargar_bd.py             aplica el esquema y carga todo
  python cargar_bd.py --preparar  solo crea .env a partir de .env.example (contraseña aleatoria) si no existe
Códigos de salida: 0 bien (aunque falle algún fichero suelto, que queda en sync.log), 2 sin conexión.
"""
import argparse
import json
import logging
import secrets
import sys
import time
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"
ENV = ROOT / ".env"
ENV_EJEMPLO = ROOT / ".env.example"
ESQUEMA = ROOT / "db" / "esquema.sql"
DIARIOS = ["stats", "sleep", "hrv", "heart_rate", "stress", "body_battery",
           "spo2", "respiration", "steps", "training_readiness"]
METRICAS = {
    "lactato": "lactate/lactate_threshold.json",
    "vo2max": "performance/vo2max.json",
    "predicciones": "performance/race_predictions.json",
    "perfil": "profile/user_profile.json",
    "dispositivos": "profile/devices.json",
}

logging.basicConfig(filename=ROOT / "sync.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("bd")


def preparar_env():
    """Crea .env desde .env.example con una contraseña aleatoria, solo si no existe."""
    if ENV.exists():
        return False
    texto = ENV_EJEMPLO.read_text(encoding="utf-8")
    texto = texto.replace("POSTGRES_PASSWORD=cambia-esto", "POSTGRES_PASSWORD=" + secrets.token_urlsafe(24))
    ENV.write_text(texto, encoding="utf-8")
    return True


def leer_env():
    cfg = {}
    for linea in ENV.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            k, v = linea.split("=", 1)
            cfg[k.strip()] = v.strip()
    return cfg


def conectar():
    import pg8000.native
    cfg = leer_env()
    return pg8000.native.Connection(
        user=cfg.get("POSTGRES_USER", "garmin"), password=cfg["POSTGRES_PASSWORD"],
        database=cfg.get("POSTGRES_DB", "garmin"), host="127.0.0.1",
        port=int(cfg.get("POSTGRES_PORT", "5432")), timeout=10)


def leer_json(f):
    return json.loads(f.read_text(encoding="utf-8"))


def aplicar_esquema(con):
    sql = "\n".join(l for l in ESQUEMA.read_text(encoding="utf-8").splitlines() if not l.strip().startswith("--"))
    for sentencia in sql.split(";"):
        if sentencia.strip():
            con.run(sentencia)


def cargar_actividades(con):
    n = 0
    for f in sorted((DATA / "activities").glob("*.json")):
        if f.name.startswith("_"):
            continue
        try:
            a = leer_json(f)
            det = DATA / "activity_detail" / f.name
            detalle = leer_json(det) if det.exists() else None
            inicio = a.get("startTimeLocal")
            con.run(
                "INSERT INTO actividades (id, inicio, tipo, nombre, distancia_m, duracion_s, fc_media, calorias, datos, detalle, actualizado) "
                "VALUES (:id, CAST(:inicio AS TIMESTAMP), :tipo, :nombre, :dist, :dur, :fc, :cal, CAST(:datos AS JSONB), CAST(:detalle AS JSONB), now()) "
                "ON CONFLICT (id) DO UPDATE SET inicio=EXCLUDED.inicio, tipo=EXCLUDED.tipo, nombre=EXCLUDED.nombre, "
                "distancia_m=EXCLUDED.distancia_m, duracion_s=EXCLUDED.duracion_s, fc_media=EXCLUDED.fc_media, "
                "calorias=EXCLUDED.calorias, datos=EXCLUDED.datos, detalle=EXCLUDED.detalle, actualizado=now()",
                id=a["activityId"], inicio=inicio, tipo=(a.get("activityType") or {}).get("typeKey"),
                nombre=a.get("activityName"), dist=a.get("distance"), dur=a.get("duration"),
                fc=a.get("averageHR"), cal=a.get("calories"),
                datos=json.dumps(a, ensure_ascii=False),
                detalle=json.dumps(detalle, ensure_ascii=False) if detalle is not None else None)
            n += 1
        except Exception as e:
            log.warning("bd actividad %s: %s", f.name, e)
    return n


def cargar_diario(con):
    n = 0
    for tipo in DIARIOS:
        for f in sorted((DATA / tipo).glob("????-??-??.json")):
            try:
                con.run(
                    "INSERT INTO diario (fecha, tipo, datos, actualizado) VALUES (CAST(:fecha AS DATE), :tipo, CAST(:datos AS JSONB), now()) "
                    "ON CONFLICT (fecha, tipo) DO UPDATE SET datos=EXCLUDED.datos, actualizado=now()",
                    fecha=f.stem, tipo=tipo, datos=json.dumps(leer_json(f), ensure_ascii=False))
                n += 1
            except Exception as e:
                log.warning("bd diario %s/%s: %s", tipo, f.name, e)
    return n


def cargar_pesos(con):
    filas = []
    bc = DATA / "weight" / "body_composition.json"
    if bc.exists():
        for x in leer_json(bc).get("dateWeightList") or []:
            if x.get("weight"):
                filas.append((x["calendarDate"], "garmin", round(x["weight"] / 1000, 1)))
    man = DATA / "weight" / "manual.json"
    if man.exists():
        for d, kg in leer_json(man).get("series", []):
            filas.append((d, "manual", round(float(kg), 1)))
    # Garmin puede dar varios pesajes el mismo día: se queda el último de la lista
    unicos = {(d, o): kg for d, o, kg in filas}
    for (d, o), kg in unicos.items():
        con.run(
            "INSERT INTO pesos (fecha, origen, kg, actualizado) VALUES (CAST(:fecha AS DATE), :origen, :kg, now()) "
            "ON CONFLICT (fecha, origen) DO UPDATE SET kg=EXCLUDED.kg, actualizado=now()",
            fecha=d, origen=o, kg=kg)
    return len(unicos)


def cargar_metricas(con):
    n = 0
    for nombre, ruta in METRICAS.items():
        f = DATA / ruta
        if not f.exists():
            continue
        try:
            con.run(
                "INSERT INTO metricas (nombre, datos, actualizado) VALUES (:nombre, CAST(:datos AS JSONB), now()) "
                "ON CONFLICT (nombre) DO UPDATE SET datos=EXCLUDED.datos, actualizado=now()",
                nombre=nombre, datos=json.dumps(leer_json(f), ensure_ascii=False))
            n += 1
        except Exception as e:
            log.warning("bd métrica %s: %s", nombre, e)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preparar", action="store_true", help="solo crear .env si no existe")
    args = ap.parse_args()

    if args.preparar:
        print(".env creado con una contraseña aleatoria" if preparar_env() else ".env ya existe")
        return 0
    if not ENV.exists():
        preparar_env()

    t0 = time.time()
    try:
        con = conectar()
    except Exception as e:
        log.error("bd: sin conexión (%s)", e)
        print(f"Base de datos no disponible: {e}")
        return 2
    try:
        aplicar_esquema(con)
        filas = {
            "actividades": cargar_actividades(con),
            "diario": cargar_diario(con),
            "pesos": cargar_pesos(con),
            "metricas": cargar_metricas(con),
        }
        seg = round(time.time() - t0, 2)
        con.run("INSERT INTO cargas (filas, segundos) VALUES (CAST(:f AS JSONB), :s)", f=json.dumps(filas), s=seg)
    finally:
        con.close()
    resumen = ", ".join(f"{k} {v}" for k, v in filas.items())
    log.info("BD OK (%s; %.1f s)", resumen, seg)
    print(f"Base de datos actualizada: {resumen} ({seg:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
