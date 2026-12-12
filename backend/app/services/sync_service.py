"""Sincronización con Garmin Connect (spec 0089, T026): lo que hacían garmin_sync.py y garmin_details.py.

Solo lee de Garmin. `bd` es el repositorio de datos y `api` el cliente: se pasan desde fuera. Perder la base
(PlanError) interrumpe; cualquier otro fallo suelto se anota y sigue. Las actividades borradas en Garmin solo se
borran de la base si se pide (`borrar`).
"""
import logging
import time
from datetime import date, timedelta

from app.domain.errors import PlanError

log = logging.getLogger("sync")

DAILY = {
    "stats": "get_stats",
    "sleep": "get_sleep_data",
    "heart_rate": "get_heart_rates",
    "stress": "get_all_day_stress",
    "body_battery": "get_body_battery",
    "hrv": "get_hrv_data",
    "spo2": "get_spo2_data",
    "respiration": "get_respiration_data",
    "steps": "get_steps_data",
    "training_readiness": "get_training_readiness",
}


VENTANA_ACTIVIDADES = 30  # días en los que se buscan cambios y borrados
VENTANA_HUECOS = 90       # días en los que se buscan datos diarios que falten
VENTANA_REPASO = 7        # días cuyas actividades se vuelven a bajar completas aunque no cambien (spec 0069)


APARTADOS = ("splits", "hr_zones", "exercise_sets", "series", "weather")


def apartados(tipo):
    """Los apartados que debe tener el detalle de una actividad de ese tipo."""
    return [k for k in APARTADOS if k != "exercise_sets" or "strength" in tipo]


def bajar_detalle(api, i, claves):
    """Pide a Garmin esos apartados. El que falla no aparece en el resultado: se reintenta otro día."""
    calls = {
        "splits": "get_activity_splits",
        "hr_zones": "get_activity_hr_in_timezones",
        "exercise_sets": "get_activity_exercise_sets",
        "series": "get_activity_details",
        "weather": "get_activity_weather",
    }
    d = {}
    for k in claves:
        try:
            extra = {"maxchart": 300, "maxpoly": 0} if k == "series" else {}
            d[k] = getattr(api, calls[k])(i, **extra)
        except Exception as e:
            log.warning("detail %s %s: %s", i, k, e)
        time.sleep(0.3)
    return d


def incompletos(filas):
    """(id, apartados que faltan) a partir de BD.claves_detalle()."""
    for i, tipo, tiene in filas:
        faltan = [k for k in apartados(tipo) if k not in tiene]
        if faltan:
            yield i, faltan


def dias_a_sincronizar(today, ultimo, minimo=7, primera=90):
    """Días a descargar (hoy incluido) para cubrir desde el último día descargado hasta hoy."""
    if ultimo is None:
        return primera
    return max(minimo, (today - ultimo).days + 1)


def huecos(today, dias, guardados):
    """(fecha, tipo) sin fila en los últimos 90 días, antes de los `dias` que ya se van a descargar.
    `guardados` es {tipo: fechas guardadas}; de cada tipo solo cuenta desde su primer día."""
    limite = today - timedelta(days=VENTANA_HUECOS - 1)
    faltan = []
    for tipo, fechas in guardados.items():
        if not fechas:
            continue
        d = max(limite, date.fromisoformat(min(fechas)))
        while d <= today - timedelta(days=dias):
            if d.isoformat() not in fechas:
                faltan.append((d.isoformat(), tipo))
            d += timedelta(days=1)
    return sorted(faltan)


def comparables(a):
    """Los campos cuyo cambio obliga a actualizar. Lo demás Garmin lo recalcula y daría cambios falsos."""
    def numero(v):
        return None if v is None else round(float(v))

    return {"nombre": a.get("activityName"), "tipo": (a.get("activityType") or {}).get("typeKey"),
            "inicio": a.get("startTimeLocal"), "distancia": numero(a.get("distance")), "duracion": numero(a.get("duration"))}


def cambios(guardada, nueva):
    """Nombres de los campos comparados que son distintos."""
    a, b = comparables(guardada), comparables(nueva)
    return {k for k in a if a[k] != b[k]}


def sincronizar_actividades(api, bd, today, days, borrar, cuenta):
    """Nuevas, cambiadas y borradas con una sola lista de Garmin. Si la lista falla, no se toca nada."""
    start = (today - timedelta(days=max(days, VENTANA_ACTIVIDADES))).isoformat()
    lista = api.get_activities_by_date(start, today.isoformat())
    if not lista:
        return  # una lista vacía puede ser un fallo: no se marca ni se borra nada
    ids = bd.ids_actividades()
    periodo = bd.actividades_desde(start)
    # Las de los últimos días se repasan enteras aunque no cambien: Garmin recalcula VO2, carga, efecto… (spec 0069)
    desde_repaso = (today - timedelta(days=VENTANA_REPASO - 1)).isoformat()

    for a in lista:
        i = a["activityId"]
        nueva = i not in ids
        repasar = False
        if nueva:
            guardada, distintos = {}, set()
        elif i in periodo:
            guardada = periodo[i][1]
            distintos = cambios(guardada, a)
            repasar = periodo[i][0] >= desde_repaso
            if not distintos and not repasar:
                continue
        else:
            continue  # guardada con una fecha anterior al periodo: no hay con qué comparar
        datos = {**guardada, **a}
        # El resumen completo se pide para las nuevas, las que cambian en algo más que el nombre y las que se repasan
        rehacer = bool(distintos - {"nombre"}) or repasar
        if nueva or rehacer:
            try:
                datos["_details"] = api.get_activity(i)
            except Exception as e:
                log.warning("activity %s: %s", i, e)
        if nueva:
            cuenta["actividades_nuevas"] += intentar(f"activity {i}", lambda: bd.guardar_actividad(datos))
            continue
        # Primero el detalle: si se corta aquí, la actividad sigue distinta y se repite la próxima vez
        if rehacer:
            tipo = comparables(datos)["tipo"] or ""
            detalle = bajar_detalle(api, i, apartados(tipo))
            sobra = None if "strength" in tipo else "exercise_sets"
            if not intentar(f"detail {i}", lambda: bd.guardar_detalle(i, detalle, quitar=sobra)):
                continue
        if intentar(f"activity {i}", lambda: bd.guardar_actividad(datos)):
            if distintos:
                cuenta["actividades_actualizadas"] += 1
                print(f"Actividad actualizada: {i} ({', '.join(sorted(distintos))})")
            else:
                cuenta["actividades_repasadas"] += 1

    # El primer día del periodo no cuenta: Garmin y la base de datos podrían cortarlo de forma distinta
    en_garmin = {a["activityId"] for a in lista}
    for i, (dia, _) in sorted(periodo.items(), key=lambda x: (x[1][0], x[0])):
        if i in en_garmin or not start < dia <= today.isoformat():
            continue
        cuenta["actividades_borradas_en_garmin"] += 1
        if not borrar:
            print(f"Actividad {i} del {dia}: ya no está en Garmin; se conserva (--borrar-eliminadas para borrarla)")
            log.warning("activity %s del %s no está en Garmin; se conserva", i, dia)
        elif intentar(f"borrar activity {i}", lambda: bd.borrar_actividad(i)):
            print(f"Actividad {i} del {dia}: ya no está en Garmin; borrada de la base")
            log.info("activity %s del %s borrada de la base", i, dia)


def material(api, today):
    """Zapatillas en uso (spec 0055): solo consultas de lectura. None si no hay ninguna.
    Si faltan los kilómetros de un par, falla todo para no sustituir lo guardado por datos a medias."""
    perfil = api.get_device_last_used().get("userProfileNumber")
    pares = []
    for g in api.get_gear(perfil) or []:
        if g.get("gearTypeName") != "Shoes" or g.get("gearStatusName") != "active":
            continue
        time.sleep(0.3)
        uso = api.get_gear_stats(g["uuid"]) or {}
        if uso.get("totalDistance") is None:
            raise ValueError("Garmin no ha dado los kilómetros de un par")
        nombre = g.get("displayName") or g.get("customMakeModel") or " ".join(
            x for x in (g.get("gearMakeName"), g.get("gearModelName")) if x) or "Zapatillas"
        limite = g.get("maximumMeters") or 0
        pares.append({"nombre": nombre, "km": round(uso["totalDistance"] / 1000, 1),
                      "actividades": uso.get("totalActivities"),
                      "limite_km": round(limite / 1000) if limite > 0 else None})
    return {"fecha": today.isoformat(), "zapatillas": pares} if pares else None


def _principal(por_dispositivo):
    """El dato del reloj principal. No se guarda ningún identificador."""
    valores = list((por_dispositivo or {}).values())
    return next((v for v in valores if v.get("primaryTrainingDevice")), valores[0] if valores else None)


def entrenamiento(api, today, atras=7):
    """(estado, equilibrio) del último día con datos entre hoy y los 7 anteriores (spec 0055); cada uno puede ser None."""
    estado = equilibrio = None
    limite = (today - timedelta(days=atras)).isoformat()
    for n in range(atras + 1):
        if n:
            time.sleep(0.3)
        dia = (today - timedelta(days=n)).isoformat()
        r = api.get_training_status(dia) or {}
        v = _principal((r.get("mostRecentTrainingStatus") or {}).get("latestTrainingStatusData"))
        if not estado and v and v.get("trainingStatusFeedbackPhrase") and (v.get("calendarDate") or dia) >= limite:
            carga = v.get("acuteTrainingLoadDTO") or {}
            estado = {"fecha": v.get("calendarDate") or dia, "codigo": v["trainingStatusFeedbackPhrase"],
                      "tendencia": v.get("fitnessTrend"), "carga_aguda": carga.get("dailyTrainingLoadAcute"),
                      "carga_cronica": carga.get("dailyTrainingLoadChronic"),
                      "ratio": carga.get("dailyAcuteChronicWorkloadRatio"), "ratio_estado": carga.get("acwrStatus")}
        b = _principal((r.get("mostRecentTrainingLoadBalance") or {}).get("metricsTrainingLoadBalanceDTOMap"))
        if not equilibrio and b and b.get("monthlyLoadAerobicLow") is not None and (b.get("calendarDate") or dia) >= limite:
            equilibrio = {"fecha": b.get("calendarDate") or dia, "codigo": b.get("trainingBalanceFeedbackPhrase"), "filas": [
                {"clave": clave, "valor": b.get(campo), "min": b.get(campo + "TargetMin"), "max": b.get(campo + "TargetMax")}
                for clave, campo in (("baja", "monthlyLoadAerobicLow"), ("alta", "monthlyLoadAerobicHigh"),
                                     ("anaerobica", "monthlyLoadAnaerobic"))]}
        if estado and equilibrio:
            break
    return estado, equilibrio


def guardar_material_y_estado(api, bd, today):
    """Zapatillas, estado y equilibrio. Lo que falle o llegue vacío no sustituye a lo guardado."""
    def zapatillas():
        m = material(api, today)
        if m:
            bd.guardar_metrica("material", m)

    def estado():
        e, b = entrenamiento(api, today)
        if e:
            bd.guardar_metrica("estado_entrenamiento", e)
        if b:
            bd.guardar_metrica("equilibrio_carga", b)

    intentar("material", zapatillas)
    intentar("estado de entrenamiento", estado)


class SincronizacionIncompleta(Exception):
    """La lista de actividades de Garmin ha fallado: lo demás se ha guardado, pero no se puede decir «Sync OK»
    (spec 0096, P11). Un reintento es seguro: lo guardado se escribe con upsert."""


def intentar(que, accion, nivel=logging.WARNING):
    """Un fallo suelto se anota y no para el resto; perder la base de datos, sí."""
    try:
        accion()
        return True
    except PlanError:
        raise
    except Exception as e:
        log.log(nivel, "%s: %s", que, e)
        return False


def sincronizar(bd, api, dias=None, desde_fecha=None, solo_actividades=False, borrar=False, t0=None):
    """La sincronización completa. Escribe los avisos y el resumen por la salida estándar y devuelve los recuentos."""
    t0 = t0 or time.time()
    today = date.today()
    days = dias or dias_a_sincronizar(today, bd.ultimo_dia())

    if desde_fecha:
        days = (today - date.fromisoformat(desde_fecha)).days + 1
    desde = (today - timedelta(days=days - 1)).isoformat()
    print(f"Sincronizando {days} días, desde {desde} hasta hoy", flush=True)
    log.info("Sync desde %s (%d días)", desde, days)
    cuenta = {"diario": 0, "huecos": 0, "actividades_nuevas": 0, "actividades_actualizadas": 0,
              "actividades_repasadas": 0, "actividades_borradas_en_garmin": 0}
    for i in range(0 if solo_actividades else days):
        d = (today - timedelta(days=i)).isoformat()
        if days > 3 and i:
            time.sleep(0.3)  # recuperación larga: no saturar la API
        for tipo, method in DAILY.items():
            cuenta["diario"] += intentar(f"{tipo} {d}", lambda: bd.guardar_diario(d, tipo, getattr(api, method)(d)))

    # Huecos: días y tipos sin guardar, anteriores a los que se acaban de descargar
    def rellenar():
        for d, tipo in huecos(today, days, {t: bd.dias_guardados(t) for t in DAILY}):
            time.sleep(0.3)
            cuenta["huecos"] += intentar(f"hueco {tipo} {d}",
                                         lambda: bd.guardar_diario(d, tipo, getattr(api, DAILY[tipo])(d)))

    if not solo_actividades:
        intentar("huecos", rellenar, logging.ERROR)

    # Actividades: nuevas, cambiadas y borradas; el detalle de las nuevas lo baja garmin_details.py
    actividades_ok = intentar("activities", lambda: sincronizar_actividades(api, bd, today, days, borrar, cuenta),
                              logging.ERROR)

    intentar("profile", lambda: bd.guardar_metrica("perfil", api.get_user_profile()))
    intentar("devices", lambda: bd.guardar_metrica("dispositivos", api.get_devices()))

    # Peso: último año de pesajes (báscula o registro manual en Garmin Connect)
    intentar("weight", lambda: bd.guardar_composicion(
        api.get_body_composition((today - timedelta(days=365)).isoformat(), today.isoformat())))

    # Umbral de lactato (ritmo, FC y potencia): histórico de 2 años, la API admite tramos de 366 días como máximo
    def lactato():
        lt = {"speed": [], "heart_rate": [], "power": []}
        end = today
        for _ in range(2):
            start_lt = end - timedelta(days=364)
            r = api.get_lactate_threshold(latest=False, start_date=start_lt, end_date=end)
            for k in lt:
                lt[k] += r.get(k) or []
            end = start_lt - timedelta(days=1)
        bd.guardar_metrica("lactato", lt)

    intentar("lactate", lactato)

    # VO2 max y predicciones de carrera por día (spec 0068), más la predicción de hoy: último año
    def rendimiento():
        y0 = (today - timedelta(days=364)).isoformat()
        bd.guardar_metrica("vo2max", api.get_max_metrics_range(y0, today.isoformat(), aggregation="daily"))
        preds = api.get_race_predictions(y0, today.isoformat(), "daily") or []
        preds.append(api.get_race_predictions())
        bd.guardar_metrica("predicciones", preds)

    intentar("performance", rendimiento)
    guardar_material_y_estado(api, bd, today)

    intentar("cargas", lambda: bd.registrar_carga(cuenta, time.time() - t0))
    resumen = (f"{cuenta['diario']} registros diarios, {cuenta['huecos']} huecos rellenados, "
               f"{cuenta['actividades_nuevas']} actividades nuevas, {cuenta['actividades_actualizadas']} actualizadas, "
               f"{cuenta['actividades_repasadas']} repasadas, {cuenta['actividades_borradas_en_garmin']} que ya no están en Garmin")
    if not actividades_ok:
        log.error("Sync INCOMPLETA (%d días, desde %s; %s): falló la lista de actividades", days, desde, resumen)
        print(f"Sync INCOMPLETA ({days} días, desde {desde}): {resumen}. Falló la lista de actividades.")
        raise SincronizacionIncompleta(resumen)
    log.info("Sync OK (%d días, desde %s; %s)", days, desde, resumen)
    print(f"Sync OK ({days} días, desde {desde}): {resumen}")
    return cuenta


def completar_detalles(bd, conectar):
    """Baja los apartados que falten de cada actividad. `conectar()` solo se llama si hay algo pendiente."""
    pendientes = list(incompletos(bd.claves_detalle()))
    n = 0
    if pendientes:
        api = conectar()
        for i, faltan in pendientes:
            d = bajar_detalle(api, i, faltan)
            if not d:
                continue
            try:
                bd.guardar_detalle(i, d)
            except PlanError:
                raise
            except Exception as e:
                log.warning("detail %s: %s", i, e)
                continue
            n += 1
            print(n, i, flush=True)
    return n
