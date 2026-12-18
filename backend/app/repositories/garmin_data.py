"""Los datos de Garmin en la base (spec 0089, T014 y T029): lo que hacía datos_bd.py. Siempre del usuario activo y
con upsert."""
import json
import logging
import threading

from app.domain.errors import NoExiste, PlanError
from app.repositories import connection

CANDADO_SYNC = 103_0005  # clave del candado de sincronizar (spec 0103, D5)
ErrorBD = PlanError  # mismos mensajes sin la cadena de conexión
log = logging.getLogger("bd")

DIARIOS = ("stats", "sleep", "hrv", "heart_rate", "stress", "body_battery",
           "spo2", "respiration", "steps", "training_readiness")
METRICAS = ("lactato", "vo2max", "predicciones", "perfil", "dispositivos", "composicion",
            "material", "estado_entrenamiento", "equilibrio_carga")

# Campos de la báscula (spec 0060): (mínimo, máximo, decimales). Los mismos límites que la tabla.
BASCULA = {"peso": (30, 250, 2), "imc": (10, 80, 1), "puntuacion": (0, 100, 0), "grasa": (2, 70, 1), "grasa_perder": (-50, 100, 1),
           "agua": (20, 80, 1), "visceral": (1, 60, 0), "osea": (0.5, 10, 2), "musculo": (10, 150, 2),
           "proteina": (5, 40, 1), "basal": (500, 5000, 0), "edad": (10, 120, 0)}


def _j(valor):
    return None if valor is None else json.dumps(valor, ensure_ascii=False)


class BD:
    """Conexión que se rehace una vez si se ha caído (las descargas largas pueden dejarla inactiva)."""

    def __init__(self):
        self.con = connection.conectar()
        try:
            self.usuario = connection.usuario_actual(self.con)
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

    def candado_sync(self):
        """True si esta conexión coge el candado de sincronizar (spec 0103, D5): uno solo entre el PC y la nube. Se
        suelta al cerrar la conexión."""
        return bool(self.con.run("SELECT pg_try_advisory_lock(:k)", k=CANDADO_SYNC)[0][0])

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
            self.con = connection.conectar()  # si no se puede, ErrorBD para todo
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
            "ON CONFLICT (user_id, id) DO UPDATE SET inicio=EXCLUDED.inicio, tipo=EXCLUDED.tipo, nombre=EXCLUDED.nombre, "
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

    def poner_bascula(self, fecha, valores):
        """Apunta o completa la medición de ese día; los campos que no se pasan se conservan.
        El peso, si viene, queda también como pesaje a mano (en una sola transacción)."""
        cols = list(valores)
        self.run("BEGIN")
        try:
            self.con.run(f"INSERT INTO garmin.bascula (user_id, fecha, {', '.join(cols)}) "
                         f"VALUES (:u, CAST(:f AS DATE), {', '.join(':' + c for c in cols)}) "
                         f"ON CONFLICT (user_id, fecha) DO UPDATE SET {', '.join(f'{c} = EXCLUDED.{c}' for c in cols)}, actualizado = now()",
                         u=self.usuario, f=fecha, **valores)
            if "peso" in valores:
                self.con.run("INSERT INTO garmin.pesos (user_id, fecha, origen, kg) VALUES (:u, CAST(:f AS DATE), 'manual', :kg) "
                             "ON CONFLICT (user_id, fecha, origen) DO UPDATE SET kg = EXCLUDED.kg, actualizado = now()",
                             u=self.usuario, f=fecha, kg=round(valores["peso"], 1))
            self.con.run("COMMIT")
        except Exception:
            self.con.run("ROLLBACK")
            raise

    def quitar_bascula(self, fecha):
        return bool(self.run("DELETE FROM garmin.bascula WHERE user_id = :u AND fecha = CAST(:f AS DATE) RETURNING 1",
                             u=self.usuario, f=fecha))

    def basculas(self):
        return self.run(f"SELECT fecha, {', '.join(BASCULA)} FROM garmin.bascula WHERE user_id = :u ORDER BY fecha", u=self.usuario)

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


def _numero(v):
    return None if v is None else float(v)


def valores_bascula(pares):
    """{campo: número} de una lista «campo=valor»; ErrorBD si un campo no existe o se sale de rango."""
    valores = {}
    for par in pares:
        campo, _, texto = par.partition("=")
        campo = campo.strip().lower()
        if campo not in BASCULA:
            raise ErrorBD(f"campo desconocido «{campo}». Campos: {', '.join(BASCULA)}")
        minimo, maximo, decimales = BASCULA[campo]
        try:
            numero = round(float(texto.strip().replace(",", ".")), decimales)
        except ValueError:
            raise ErrorBD(f"«{campo}» necesita un número") from None
        if not minimo <= numero <= maximo:
            raise ErrorBD(f"«{campo}» fuera de rango ({minimo} a {maximo}): no se ha guardado nada")
        valores[campo] = int(numero) if decimales == 0 else numero
    if not valores:
        raise ErrorBD("usa: bascula AAAA-MM-DD campo=valor ... (por ejemplo, bascula 2026-01-15 peso=70,5 grasa=20)")
    return valores


# Las claves del detalle que lee datos_garmin._detalle_de (spec 0096, P15). El resto del JSON de Garmin no lo usa nadie
# y se queda en la base: no se lee ni se convierte. Una prueba comprueba que no falte ninguna.
DETALLE_USADO = ("splits", "hr_zones", "weather", "series", "exercise_sets")
_CLAVES_SQL = ", ".join(f"'{k}'" for k in DETALLE_USADO)
# Las series son casi todo el detalle (≈47 KB de 57 en datos reales) y el cálculo solo lee seis columnas de cada muestra
# (spec 0096, P36): clave de Garmin y su posición nueva, en el orden de datos_garmin._detalle_de.
SERIES_USADAS = ("sumDuration", "directHeartRate", "directSpeed", "directElevation", "directRunCadence", "directPower")
_VALORES_SERIES = ", ".join(f"('{k}', {i})" for i, k in enumerate(SERIES_USADAS))
_SERIES_SQL = f"""CASE WHEN k = 'series' AND jsonb_typeof(v) = 'object' THEN (
  WITH cols AS (
    SELECT w.k, w.pos, (SELECT (d.x ->> 'metricsIndex')::int
                          FROM jsonb_array_elements(CASE WHEN jsonb_typeof(v -> 'metricDescriptors') = 'array'
                                                         THEN v -> 'metricDescriptors' ELSE '[]'::jsonb END) WITH ORDINALITY d(x, o)
                         WHERE d.x ->> 'key' = w.k AND d.x ->> 'metricsIndex' ~ '^[0-9]{{1,6}}$' ORDER BY d.o DESC LIMIT 1) AS idx
      FROM (VALUES {_VALORES_SERIES}) w(k, pos)),
  usadas AS (SELECT k, idx, row_number() OVER (ORDER BY pos) - 1 AS nuevo FROM cols WHERE idx IS NOT NULL)
  SELECT jsonb_build_object(
    'metricDescriptors', coalesce((SELECT jsonb_agg(jsonb_build_object('key', usadas.k, 'metricsIndex', usadas.nuevo) ORDER BY usadas.nuevo)
                                     FROM usadas), '[]'::jsonb),
    'activityDetailMetrics', coalesce((SELECT jsonb_agg(jsonb_build_object('metrics', (
         SELECT coalesce(jsonb_agg(CASE WHEN jsonb_typeof(s.x -> 'metrics') = 'array' THEN (s.x -> 'metrics') -> usadas.idx END
                                   ORDER BY usadas.nuevo), '[]'::jsonb) FROM usadas)) ORDER BY s.o)
         FROM jsonb_array_elements(CASE WHEN jsonb_typeof(v -> 'activityDetailMetrics') = 'array'
                                        THEN v -> 'activityDetailMetrics' ELSE '[]'::jsonb END) WITH ORDINALITY s(x, o)), '[]'::jsonb))
  ) ELSE v END"""
# Solo las claves que el detalle tenga (sin añadir nulos); lo que no sea un objeto JSON se deja tal cual.
# «@c@» es la columna o el parámetro con el detalle. La misma expresión es el cuerpo de garmin.compactar_detalle(d)
# (schema.sql, lo vigila una prueba) y la de respaldo cuando la columna detalle_compacto aún no existe (spec 0096, P37).
_PLANTILLA_DETALLE = ("CASE WHEN jsonb_typeof(@c@) = 'object' THEN (SELECT coalesce(jsonb_object_agg(k, " + _SERIES_SQL +
                      f"), '{{}}'::jsonb) FROM jsonb_each(@c@) AS e(k, v) WHERE k IN ({_CLAVES_SQL})) ELSE @c@ END")
PROYECCION_DETALLE = _PLANTILLA_DETALLE.replace("@c@", "detalle")
CUERPO_COMPACTAR = _PLANTILLA_DETALLE.replace("@c@", "d")
# Solo las claves, sin tocar las series: recortarlas al leer cuesta más que traerlas enteras (medido, T202), así que
# sin la columna guardada se lee como antes de P36.
PROYECCION_DETALLE_CLAVES = ("CASE WHEN jsonb_typeof(detalle) = 'object' THEN (SELECT coalesce(jsonb_object_agg(k, v), '{}'::jsonb) "
                             f"FROM jsonb_each(detalle) AS e(k, v) WHERE k IN ({_CLAVES_SQL})) ELSE detalle END")
# Con la columna (migración de schema.sql) se lee ya compactado; una fila sin rellenar se lee con sus claves.
PROYECCION_DETALLE_GUARDADA = f"coalesce(detalle_compacto, {PROYECCION_DETALLE_CLAVES})"


# Lo que el cálculo lee del resumen de cada actividad (datos_garmin.filas_actividades): sus CLAVES, el tipo y los
# mejores tramos. El resto (≈9 KB por actividad en datos reales) no se trae de la base ni se decodifica (spec 0096, P36).
DATOS_USADOS = ("activityId", "activityName", "startTimeLocal", "distance", "duration", "calories", "averageHR",
                "maxHR", "elevationGain", "averageSpeed", "aerobicTrainingEffect", "vO2MaxValue",
                "activityTrainingLoad", "locationName", "avgStrideLength", "avgGroundContactTime",
                "avgVerticalOscillation", "avgVerticalRatio", "activityType", "fastestSplit_1000",
                "fastestSplit_1609", "fastestSplit_5000")
_DATOS_SQL = ", ".join(f"'{k}'" for k in DATOS_USADOS)
PROYECCION_DATOS = ("CASE WHEN jsonb_typeof(datos) = 'object' THEN (SELECT coalesce(jsonb_object_agg(k, v), '{}'::jsonb) "
                    f"FROM jsonb_each(datos) AS e(k, v) WHERE k IN ({_DATOS_SQL})) ELSE datos END")


def proyectar_datos(datos):
    """Lo mismo que PROYECCION_DATOS, en Python: la referencia de las pruebas de equivalencia."""
    if not isinstance(datos, dict):
        return datos
    return {k: v for k, v in datos.items() if k in DATOS_USADOS}


def _proyectar_series(series):
    """La serie con solo las columnas que se leen, con su posición nueva; lo que no es un objeto se deja tal cual."""
    if not isinstance(series, dict):
        return series
    descriptores = series.get("metricDescriptors")
    indices = {}
    for d in descriptores if isinstance(descriptores, list) else []:
        if isinstance(d, dict) and isinstance(d.get("metricsIndex"), int) and not isinstance(d.get("metricsIndex"), bool):
            indices[d.get("key")] = d["metricsIndex"]  # si se repite, la última, como el cálculo
    usadas = [(k, indices[k]) for k in SERIES_USADAS if k in indices]  # posición nueva = su lugar en esta lista
    muestras = series.get("activityDetailMetrics")
    return {"metricDescriptors": [{"key": k, "metricsIndex": n} for n, (k, _) in enumerate(usadas)],
            "activityDetailMetrics": [{"metrics": [(m["metrics"][i] if isinstance(m.get("metrics"), list)
                                                    and i < len(m["metrics"]) else None) for _, i in usadas]}
                                      for m in (muestras if isinstance(muestras, list) else [])]}


def proyectar_detalle(detalle):
    """Lo mismo que PROYECCION_DETALLE, en Python: la referencia de las pruebas de equivalencia."""
    if not isinstance(detalle, dict):
        return detalle
    return {k: (_proyectar_series(v) if k == "series" else v) for k, v in detalle.items() if k in DETALLE_USADO}


def leer_detalle_actividad(actividad_id):
    """El detalle completo (sin proyectar) de una actividad del usuario activo, para pedirlo bajo demanda (spec 0096,
    P16). NoExiste si la actividad no existe o es de otro usuario; None si existe y no tiene detalle."""
    try:
        actividad_id = int(actividad_id)
    except (TypeError, ValueError):
        raise NoExiste("Esa actividad no existe.") from None
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        filas = con.run("SELECT detalle FROM garmin.actividades WHERE user_id = :u AND id = :i", u=usuario, i=actividad_id)
    except ErrorBD:
        raise
    except Exception as e:
        raise ErrorBD(f"no se puede leer la actividad ({type(e).__name__})") from None
    finally:
        con.close()
    if not filas:
        raise NoExiste("Esa actividad no existe.")
    return filas[0][0]


# Lectura incremental (spec 0096, P35): lo ya decodificado se guarda y solo se piden las filas nuevas o cambiadas.
# Los objetos guardados los comparte cada lectura: nadie aguas abajo los modifica (lo vigila una prueba).
_FILAS = {}
_CERROJO_FILAS = threading.Lock()
MAXIMO_CUENTAS = 16  # spec 0106: lo guardado es por cuenta y como mucho de estas (se va la más antigua)


def _guardar(clave, valor):
    """Guarda lo leído de una cuenta (ya dentro del cerrojo) sin pasar de MAXIMO_CUENTAS cuentas."""
    _FILAS.pop(clave, None)
    _FILAS[clave] = valor  # al final: el orden de inserción es el de uso
    cuentas = list(dict.fromkeys(k[:2] for k in _FILAS))
    for vieja in cuentas[:-MAXIMO_CUENTAS]:
        for k in [k for k in _FILAS if k[:2] == vieja]:
            del _FILAS[k]


def olvidar_actividades():
    """Vacía lo guardado; la siguiente lectura trae todo otra vez (pruebas y cambios hechos fuera de la aplicación)."""
    with _CERROJO_FILAS:
        _FILAS.clear()


def _columna_compacta(con):
    """True si la base ya tiene garmin.actividades.detalle_compacto (se crea con backend/db/schema.sql)."""
    return bool(con.run("SELECT 1 FROM information_schema.columns WHERE table_schema = 'garmin' "
                        "AND table_name = 'actividades' AND column_name = 'detalle_compacto'"))


def _actividades_incremental(con, usuario):
    """[(datos, detalle)] por id. Una fila se vuelve a pedir si es nueva o su `actualizado` cambió (todas las
    escrituras de la aplicación lo ponen a now()); las borradas desaparecen. Se guarda por base y por usuario."""
    clave = (connection.url_base(), usuario)
    marcas = con.run("SELECT id, actualizado::text FROM garmin.actividades WHERE user_id = :u ORDER BY id", u=usuario)
    with _CERROJO_FILAS:
        guardadas = _FILAS.get(clave) or {}
    nuevas = [i for i, marca in marcas if i not in guardadas or guardadas[i][0] != marca]
    traidas = {}
    if nuevas:
        if len(nuevas) == len(marcas):
            sql, args = "WHERE user_id = :u", {"u": usuario}
        else:
            sql, args = "WHERE user_id = :u AND id = ANY(:ids)", {"u": usuario, "ids": nuevas}
        marca_de = dict(marcas)
        detalle_sql = PROYECCION_DETALLE_GUARDADA if _columna_compacta(con) else PROYECCION_DETALLE_CLAVES
        for i, datos, detalle in con.run(f"SELECT id, {PROYECCION_DATOS} AS datos, {detalle_sql} AS detalle FROM garmin.actividades {sql}",
                                         **args):
            traidas[i] = (marca_de[i], datos, detalle)
    vigentes = {i: (traidas.get(i) or guardadas[i]) for i, _ in marcas if i in traidas or i in guardadas}
    with _CERROJO_FILAS:
        _guardar(clave, vigentes)
    return [(vigentes[i][1], vigentes[i][2]) for i, _ in marcas if i in vigentes]


def _diario_incremental(con, usuario):
    """{tipo: {fecha: datos}} con la misma lectura incremental que las actividades (spec 0096, P35)."""
    clave = (connection.url_base(), usuario, "diario")
    marcas = con.run("SELECT tipo, fecha::text, actualizado::text FROM garmin.diario WHERE user_id = :u ORDER BY fecha",
                     u=usuario)
    with _CERROJO_FILAS:
        guardadas = _FILAS.get(clave) or {}
    cambiadas = [(t, f) for t, f, m in marcas if guardadas.get((t, f), (None,))[0] != m]
    traidas = {}
    if cambiadas:
        todas = len(cambiadas) == len(marcas)
        filas = con.run("SELECT tipo, fecha::text, datos FROM garmin.diario WHERE user_id = :u" + ("" if todas else
                        " AND (tipo, fecha) IN (SELECT t, f::date FROM unnest(CAST(:t AS text[]), CAST(:f AS text[])) AS x(t, f))"),
                        **({"u": usuario} if todas else {"u": usuario, "t": [t for t, _ in cambiadas],
                                                         "f": [f for _, f in cambiadas]}))
        marca_de = {(t, f): m for t, f, m in marcas}
        for t, f, datos in filas:
            traidas[(t, f)] = (marca_de[(t, f)], datos)
    vigentes = {(t, f): (traidas.get((t, f)) or guardadas[(t, f)]) for t, f, _ in marcas
                if (t, f) in traidas or (t, f) in guardadas}
    with _CERROJO_FILAS:
        _guardar(clave, vigentes)
    diario = {t: {} for t in DIARIOS}
    for t, f, _ in marcas:
        if (t, f) in vigentes:
            diario.setdefault(t, {})[f] = vigentes[(t, f)][1]
    return diario


def leer_todo():
    """Todo lo que necesita el generador, pidiendo cada tabla de una vez."""
    con = connection.conectar()
    try:
        # Una sola foto de las tablas aunque haya una sincronización a la vez
        con.run("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        usuario = connection.usuario_actual(con)
        filas = _actividades_incremental(con, usuario)
        diario = _diario_incremental(con, usuario)
        metricas = dict(con.run("SELECT nombre, datos FROM garmin.metricas WHERE user_id = :u "
                                   "AND left(nombre, 1) <> '_'", u=usuario))
        pesos = {"garmin": {}, "manual": {}}
        for fecha, origen, kg in con.run("SELECT fecha, origen, kg FROM garmin.pesos WHERE user_id = :u ORDER BY fecha", u=usuario):
            pesos[origen][fecha.isoformat()] = float(kg)
        bascula = [{"fecha": f.isoformat(), **{c: _numero(v) for c, v in zip(BASCULA, resto)}}
                   for f, *resto in con.run(f"SELECT fecha, {', '.join(BASCULA)} FROM garmin.bascula WHERE user_id = :u "
                                            "ORDER BY fecha", u=usuario)]
        sync = con.run("SELECT max(fecha) FROM garmin.cargas WHERE user_id = :u", u=usuario)[0][0]
        con.run("COMMIT")
    except ErrorBD:
        raise
    except Exception as e:
        raise ErrorBD(f"no se pueden leer los datos de la base ({type(e).__name__})") from None
    finally:
        con.close()
    return {"actividades": [d for d, _ in filas], "detalles": {d["activityId"]: det for d, det in filas if det is not None},
            "diario": diario, "metricas": metricas, "pesos": pesos,
            "bascula": bascula, "sync": sync}
