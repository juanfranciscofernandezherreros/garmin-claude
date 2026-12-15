# Investigación de 0103: viabilidad de Garmin y coste

**Fecha**: 15/12/2026 · Tareas T005 y T006 de [tasks.md](tasks.md) · Sin datos personales

## T005: Garmin desde la nube

### Lo que hay

La rama usa la **API personal oficial de Garmin** (`backend-node/garmin.mts`): una clave creada en Garmin Connect
(Ajustes → Personal API Key) se canjea en
`https://personal.connectapi.garmin.com/personalapitoken-service/personal-api/personal-api-key/token` por un token
de 24 horas, y con ese token se leen datos en el mismo host. El acceso **existe** y el canje que hace la rama
coincide con la documentación de Garmin.

- Token de 24 h, sin refresco; la clave dura 30, 90 o 180 días o un año y se renueva **a mano** en Garmin Connect
  (Garmin avisa por correo unos 7 días antes).
- Pensada para «usuarios individuales que acceden a sus propios datos», no para uso comercial. Los términos
  completos se aceptan al crear la clave; no se ha comprobado si prohíben ejecutarla desde un servidor en la nube.
- Límite de peticiones no publicado (responde 429 con `retryAfterSeconds`).

### Cobertura frente a lo que descarga `main`

`main` usa `garminconnect` + `garth` (la API interna, con usuario, contraseña y MFA). La API personal tiene 26
rutas, **todas de lectura**:

| Dato que usa `main` | API personal | Afecta a |
|---|---|---|
| Lista de actividades, detalle y parciales | sí | Actividad, Resumen, Agenda |
| Resumen diario, sueño, VFC, body battery, estrés, pasos, pulso diario | sí | Hoy, Forma, Resumen |
| Peso | sí | Peso |
| Respiración | dentro del resumen diario y del sueño | Forma |
| Zonas de pulso de la actividad, series de ejercicios, tiempo, serie completa | no o dudoso | Actividad |
| Disposición para entrenar (*training readiness*) | **no** | Hoy, Forma |
| Estado de entrenamiento, VO2 máx. | **no** / dudoso | Forma, Resumen |
| Predicciones de carrera | **no** | Resumen, Forma |
| Umbral de lactato | **no** | Forma |
| Composición corporal | **no** (solo peso) | Peso |
| Material (zapatillas) y dispositivos | **no** | Resumen |
| Entrenamientos programados y calendario | **no** | Agenda, Plan (operación 31) |
| Subir y programar entrenamientos | **no** (sin escrituras) | PDF y publicaciones (33–35) |

### Conclusión

Con la API personal **no se puede** hacer «exactamente lo mismo» desde la nube: faltan datos de varias pestañas y
todas las escrituras en Garmin. Es la parada prevista en T005: decide el propietario (decisión D1 del
[mapa](mapa.md)). Opciones:

| Opción | Qué supone | Pros | Contras |
|---|---|---|---|
| A. Sincronización en el PC, panel en la nube | `garmin_sync.py` y `garmin_details.py` siguen en el PC y escriben en la base de Amplify; la nube sirve el panel y los apuntes | Mismos datos que hoy; sin código nuevo de Garmin; sin riesgo con los términos | Para sincronizar hace falta el PC encendido; la sincronización y las escrituras en Garmin no se lanzan desde el móvil |
| B. API personal en la nube | Lo que cubre la API personal se sincroniza en la nube; lo demás deja de actualizarse | Sin PC | Pierde datos de Hoy, Forma, Resumen, Agenda y Peso; sin escrituras en Garmin; clave a renovar a mano |
| C. Mixta | API personal en la nube para lo diario; el PC completa lo que falta cuando está encendido | Lo esencial sin PC | Dos vías de sincronización que mantener; datos incompletos hasta que sincroniza el PC |
| D. Portar `garth` a Node en la nube | Usuario, contraseña y tokens de la API interna guardados cifrados en el servidor | Mismos datos sin PC | API no oficial (puede romperse o bloquearse); credenciales de Garmin en la nube, lo que choca con `privacidad.md` |

Fuentes: [Garmin, API personal](https://developer.garmin.com/gc-developer-program/personal/personal-api),
[Garmin, FAQ](https://developer.garmin.com/gc-developer-program/personal/personal-faq/),
[Garmin, soporte](https://support.garmin.com/en-US/?faq=HfTwLfw1Gn2A7WS1GdAMH8),
[connect-personal-api-ts (especificación de terceros)](https://github.com/Likenttt/connect-personal-api-ts),
[garmin-connect-mcp](https://github.com/Samiu1/garmin-connect-mcp). La lista de rutas viene de una especificación
de terceros: hay que confirmarla con una clave real antes de implementar.

## T006: plan gratuito de Amplify

- **Plan Basic** (gratuito, sin límite de tiempo): por backend, PostgreSQL con autenticación y API de datos, 1 GB
  de almacenamiento, 5 vCPU-hora de cómputo y 100 BCU-hora al mes, 100 GB de transferencia y 1 M de peticiones de
  CDN.
- **Al agotar un límite se pausa, no se cobra**; hay que reanudarlo a mano (`aws amplifygen3 backend resume`).
  Según una fuente, un backend **sin uso durante 7 días** también se pausa.
- **Tamaño actual**: el esquema `garmin` ocupa **37 MB** (46 MB la base entera), unas 27 veces por debajo de 1 GB.
- **Riesgos**: la pausa por 7 días sin uso y el cómputo mensual; se medirán en el despliegue de prueba (T031).

Fuentes (secundarias; confirmar en la consola al desplegar):
[InfoQ](https://www.infoq.com/news/2026/12/aws-amplify-relaunch-postgres/),
[AWS Builder](https://builder.aws.com/content/3MvaWd5QFhnBQnb0g1LGW2Pb0uv/aws-amplify-gen-in-practice-postgres-sign-in-and-bedrock-ai-in-one-app-and-what-changed-from-gen),
[comparativa de planes gratuitos](https://flaviocopes.com/hosting-free-tiers/),
[agentdeals](https://agentdeals.dev/vendor/aws-amplify).
