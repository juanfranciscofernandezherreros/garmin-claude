# Investigación: API personal de Garmin (spec 0107)

Fuentes: documentación de Garmin (Personal API, FAQ y Swagger, consultadas el 2026-12-18) y su cliente oficial de
ejemplo `garmin/connect-personal-api-python` (Apache 2.0), leído sin instalarlo.

## Autenticación

- Clave creada por el titular en Garmin Connect Web; caduca a los 30, 90 o 180 días o al año; Garmin avisa por correo una semana antes; solo se muestra una vez.
- `POST https://personal.connectapi.garmin.com/personalapitoken-service/personal-api/personal-api-key/token` con `Authorization: ApiKey <clave>` devuelve **el token en texto plano** (un JWT, no JSON). Su caducidad es el `exp` del JWT (24 h). Sin token de refresco.
- Las peticiones llevan `Authorization: Bearer <token>`.
- **La respuesta del token no da la caducidad de la clave**: se usa `GARMIN_PERSONAL_API_KEY_CADUCA` (Aclaraciones de la spec).
- Uso: titular y sus propios datos; Garmin dice que no es para aplicaciones comerciales con varios usuarios.

## Endpoints usados

| Apartado | Endpoint | Parámetros | Forma documentada |
|---|---|---|---|
| Lista de actividades | `GET /activitylist-service/activities/search/activities` | `start`, `limit`, `startDate`, `endDate` | lista de actividades resumidas |
| Actividad | `GET /activity-service/activity/{id}` | — | resumen de la actividad |
| Sueño | `GET /sleep-service/sleep/dailySleep` | `date` | `DailySleepDTO` **directo** (`garminconnect` lo envuelve en `dailySleepDTO` con más bloques) |
| VFC | `GET /hrv-service/hrv/{fecha}` | — | resumen y lecturas del día |
| Pulso diario | `GET /wellness-service/wellness/dailyHeartRate` | `date` | `DailyHeartRateDTO` |
| Estrés | `GET /usersummary-service/stats/stress/daily/{desde}/{hasta}` | — | por día |
| Pasos | `GET /usersummary-service/stats/steps/daily/{desde}/{hasta}` | — | por día |
| Body Battery | `GET /wellness-service/wellness/bodyBattery/reports/daily` | `startDate`, `endDate` | por día |
| Resumen diario | `GET /usersummary-service/v2/dailysummaries` | `startDate`, `endDate` | objeto con lista de días |
| Peso | `GET /weight-service/weight/range/{desde}/{hasta}` | — | `WeightRangeDTO` |
| VO2 máx. | `GET /metrics-service/metrics/maxmet/daily/{desde}/{hasta}` | `sport` opcional | por día |

## Primera conclusión

Las rutas se parecen a las internas que usa `garminconnect`, pero al menos el sueño llega con otra forma. Por eso la
correspondencia de campos se decide con las formas reales (T005): `garmin_personal.py formas` guarda en
`formas/` (ignorado por git) solo nombres y tipos de campos, y se comparan con lo que leen los cálculos y la web.

## Resultado de la comprobación (T004)

Pendiente: lo ejecuta el propietario con su clave.

## Correspondencia de campos (T005)

Pendiente de las formas reales.
