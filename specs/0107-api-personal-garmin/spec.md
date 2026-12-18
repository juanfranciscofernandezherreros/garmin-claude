# Especificación: Sincronización del propietario con la API personal de Garmin

**Carpeta**: `specs/0107-api-personal-garmin/`

**Creada**: 2026-12-18

**Estado**: en curso

**Petición**: lo que pidió el usuario: "Miramos si podemos conectarnos a Garmin con la api" y, tras descartar que otros usuarios pegaran su clave (la FAQ de Garmin dice que la API personal no está pensada para aplicaciones que sirven a varios usuarios), "Spec A: solo tu clave". Decisiones del propietario en el chat: alcance **mixto**, clave en **PC y nube**, **aviso en el panel** por caducidad y una **primera tarea que solo compruebe la conexión**. Pruebas de aceptación al final de la implementación; dudas, preguntadas de forma interactiva.

**Aportación a la media**: indirecta; la sincronización de actividades, sueño, VFC y pulso en reposo deja de depender del inicio de sesión con usuario y contraseña, que Garmin bloquea o verifica a menudo, así que los datos de la preparación llegan con menos cortes. No cambia el plan, los objetivos ni los ritmos.

## Contexto

Garmin ofrece la **Garmin Connect Personal API**: el titular de una cuenta crea en Garmin Connect Web una clave personal (caduca a los 30, 90 o 180 días o al año; Garmin avisa por correo una semana antes), la cambia por un token de acceso de 24 horas (sin token de refresco) y con él lee sus propios datos en `https://personal.connectapi.garmin.com`. Es **solo lectura** y **solo para los datos del titular**.

Comparada con la sincronización actual (`garminconnect` con tokens o con usuario y contraseña):

| Apartado | API personal |
|---|---|
| Lista de actividades, actividad y archivo .FIT | sí |
| Sueño, VFC, estrés, Body Battery, pulso diario, pasos | sí |
| Peso y composición, VO2 máx. (maxmet) | sí |
| Detalle de actividad: vueltas, zonas FC, series, gráficas, tiempo | no (solo el .FIT) |
| Estado y preparación para el entrenamiento, respiración | no |
| Predicciones de carrera, umbral de lactato | no |
| Material (zapatillas) y dispositivos | no |
| Crear y programar entrenamientos (PDF, plan) | no |

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Comprobar que la clave conecta (Prioridad: P1)

El propietario pone su clave personal como secreto de Amplify y pulsa «Comprobar Garmin» en la página Cuenta del panel: se pide un token y se leen las actividades de los últimos 7 días, sin guardar nada, y le dice en una frase si funciona, cuándo caduca la clave y la forma (sin valores) de cada respuesta. En el PC existe la misma comprobación como orden (`garmin_personal.py comprobar`), opcional.

**Por qué esta prioridad**: antes de cambiar la sincronización hay que saber que la clave sirve y qué devuelve Garmin.

**Prueba independiente**: el botón «Comprobar Garmin» con la clave del propietario en producción o preview; sin la clave o con una clave inválida, un mensaje claro y sin datos.

**Escenarios de aceptación**:

1. **Dado** una clave válida en `.env`, **cuando** se ejecuta la comprobación, **entonces** dice «Conexión correcta» con el número de actividades leídas y no escribe nada en la base.
2. **Dado** una clave ausente, inválida o caducada, **cuando** se ejecuta, **entonces** dice qué falla («falta la clave», «Garmin rechaza la clave») sin mostrar la clave ni la respuesta de Garmin.

---

### Historia 2 - Sincronización mixta (Prioridad: P1)

Al sincronizar (PC o nube), lo que cubre la API personal se descarga por ella y lo demás sigue por el método actual mientras funcione. Si el método actual falla o pide verificación, los apartados de la API personal se guardan igual y el resto se salta con aviso.

**Por qué esta prioridad**: es el cambio que aporta valor: menos cortes en los datos que más se miran (actividades, sueño, VFC).

**Prueba independiente**: sincronizar con los dos métodos disponibles, solo con la clave personal y solo con el método actual; comparar en Hoy, Forma, Actividad y Peso.

**Escenarios de aceptación**:

1. **Dado** la clave personal y el método actual disponibles, **cuando** se sincroniza, **entonces** las pestañas enseñan lo mismo que antes del cambio.
2. **Dado** solo la clave personal (el método actual falla o pide verificación), **cuando** se sincroniza, **entonces** se guardan actividades, sueño, VFC, estrés, Body Battery, pulso, pasos, peso y VO2 máx., y el resultado dice qué apartados se han saltado.
3. **Dado** sin clave personal, **cuando** se sincroniza, **entonces** todo funciona como hoy.

---

### Historia 3 - Aviso de caducidad (Prioridad: P2)

El panel avisa cuando a la clave personal le quedan 7 días o menos y cuando ya ha caducado o Garmin la rechaza.

**Por qué esta prioridad**: sin el aviso, la sincronización se cortaría en silencio cuando caduque.

**Prueba independiente**: con fechas de caducidad simuladas (dentro de 30 días, de 5 días y pasada) y con un rechazo simulado de Garmin.

**Escenarios de aceptación**:

1. **Dado** una clave que caduca en 7 días o menos, **cuando** el propietario abre el panel, **entonces** ve «La clave de Garmin caduca el …» con el enlace para renovarla.
2. **Dado** una clave caducada o rechazada, **cuando** se sincroniza, **entonces** no se reintenta en bucle y el panel dice que hay que renovarla, sin datos de la respuesta.
3. **Dado** cualquier otra cuenta que no sea la del propietario, **cuando** abre el panel, **entonces** no ve este aviso.

### Casos límite

- Token de 24 h caducado a mitad de una sincronización: se pide otro una vez; si falla, se para ese apartado con aviso.
- Respuesta de la API personal con forma distinta a la que guarda hoy la base: no se guarda mal; ese apartado sigue por el método actual hasta adaptarlo (ver FR-005).
- Límite de peticiones de Garmin (HTTP 429): se para sin reintentar en bucle y se dice.
- Servidor de China (`.cn`): fuera de alcance; solo `personal.connectapi.garmin.com`.
- Base local apagada o Amplify sin conexión: igual que hoy.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE leer la clave personal solo de la configuración: secreto de Amplify que pone el propietario y que el puente pasa a la Lambda solo en `POST /api/v1/sync` y `POST /api/v1/garmin-personal/comprobacion` de la cuenta propietaria; en el PC, opcionalmente de `.env`. Nunca de la petición del navegador ni de la base.
- **FR-002**: El sistema DEBE cambiar la clave por un token de acceso en `POST /personalapitoken-service/personal-api/personal-api-key/token` y reutilizarlo mientras sea válido, sin guardarlo en disco, base ni registros.
- **FR-003**: El botón «Comprobar Garmin» de la página Cuenta (solo la cuenta propietaria; `POST /api/v1/garmin-personal/comprobacion`) DEBE pedir el token, leer las actividades de los últimos 7 días y la forma sin valores de cada endpoint, sin escribir en la base ni en Garmin, y decir si conecta (Historia 1). En el PC, la orden `garmin_personal.py comprobar` hace lo mismo.
- **FR-004**: La sincronización DEBE usar la API personal para: lista y resumen de actividades, sueño, VFC, estrés, Body Battery, pulso diario, pasos, peso y VO2 máx.; y el método actual para el resto (tabla del Contexto).
- **FR-005**: Lo que guarde la API personal en la base DEBE quedar con la forma que ya leen los cálculos y la web. Si un apartado no se puede adaptar sin perder datos, sigue por el método actual y se apunta en Pendientes.
- **FR-006**: Si el método actual falla o pide verificación, la sincronización DEBE guardar igualmente los apartados de la API personal y devolver qué apartados se han saltado, sin datos de la respuesta.
- **FR-007**: Sin clave personal configurada, la sincronización DEBE comportarse exactamente como hoy.
- **FR-008**: El panel DEBE avisar a la cuenta propietaria cuando la clave caduque en 7 días o menos, y cuando esté caducada o sea rechazada, con el enlace `https://connect.garmin.com/app/settings/personalApiToken`. Ninguna otra cuenta ve el aviso.
- **FR-009**: Un rechazo de la clave o un 429 DEBEN parar la sincronización de esos apartados sin reintentos en bucle.
- **FR-010**: Se conservan las protecciones actuales: nunca `--borrar-eliminadas` desde la API ni desde la nube, candado de sincronización, nada se escribe en Garmin Connect, y crear o programar entrenamientos (PDF y plan) siguen igual.

### Datos implicados

- **Clave personal y token**: secretos del propietario; solo en memoria del proceso que sincroniza.
- **Fecha de caducidad de la clave**: dato no sensible para el aviso; se toma de Garmin si lo devuelve y, si no, de `GARMIN_PERSONAL_API_KEY_CADUCA`, que pone el propietario (ver Aclaraciones).
- **Actividades y métricas diarias**: las mismas tablas de `garmin` de hoy, con `user_id` del propietario.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: «Comprobar Garmin» dice «Conexión correcta» con la clave del propietario, no escribe filas en la base y ninguna otra cuenta ve el botón ni puede llamar a la ruta.
- **SC-002**: Con la sincronización mixta, Hoy, Forma, Actividad y Peso enseñan lo mismo que con el método actual (prueba de equivalencia con datos sintéticos y revisión del propietario con los reales).
- **SC-003**: Con el método actual fallando, la sincronización guarda los apartados de la API personal y lista los saltados.
- **SC-004**: El aviso de caducidad aparece a 7 días o menos y con la clave caducada, solo para la cuenta propietaria, en escritorio y a 375 px.
- **SC-005**: Ni la clave ni el token aparecen en registros, errores, respuestas de la API, git ni ficheros (prueba que lo busca).
- **SC-006**: `comprobar.py ci`, las pruebas del frontend y `node --test app/_lib/` terminan en OK.

## Aclaraciones

Respondidas por el propietario el 2026-12-18:

- **Prioridad**: lo que cubre la API personal va siempre por ella, aunque el método actual funcione (FR-004).
- **Caducidad**: si Garmin no la devuelve, el propietario pone `GARMIN_PERSONAL_API_KEY_CADUCA` (AAAA-MM-DD) en `.env` y en Amplify al crear la clave (FR-008).
- **Usuario y contraseña de Garmin en la nube** (spec 0103, D5): se mantienen, porque hacen falta para lo que la API personal no cubre y para crear entrenamientos del PDF (FR-010).
- **Formas distintas**: si adaptar un apartado es costoso, sigue por el método actual y se apunta en Pendientes (FR-005).

## Supuestos

- La API personal se usa solo con la cuenta del propietario y para sus datos, que es el uso que Garmin describe.
- Las pruebas de aceptación se agrupan al final de la implementación, por decisión del propietario; la comprobación de conexión de la Historia 1 no es una prueba de aceptación.

## Datos sensibles *(obligatorio)*

- Toca datos de salud (sueño, VFC, pulso, peso) del propietario, en las mismas tablas y con las mismas reglas que hoy.
- La clave personal es una credencial: no va a git, ficheros, registros, errores, respuestas de la API ni al chat; ningún agente la lee ni la muestra. La pone el propietario en `.env` y en los secretos de producción.
- Solo se llama a `personal.connectapi.garmin.com`; ningún dato sale a otro servicio.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Conectar Garmin de otros usuarios con el programa de desarrolladores (Starter) cuando Garmin conceda acceso | chat 2026-12-18 | media | pendiente |
| P2 | Sacar vueltas y zonas del .FIT para dejar de depender del método actual en el detalle | chat 2026-12-18 | baja | pendiente |
| P3 | Que otros usuarios peguen su clave personal: descartado, Garmin dice que la API personal no es para aplicaciones con varios usuarios | chat 2026-12-18 | — | descartado |

## Registro de cambios de la spec

- 2026-12-18 — creada en borrador con las decisiones del propietario en el chat (alcance mixto, PC y nube, aviso en el panel, comprobación de conexión primero).
- 2026-12-18 — aclaraciones del propietario: API personal siempre para lo que cubre, `GARMIN_PERSONAL_API_KEY_CADUCA` si Garmin no da la fecha, se mantienen usuario y contraseña en la nube y los apartados costosos de adaptar siguen por el método actual.
- 2026-12-18 — spec aprobada por el propietario («Apruebo la spec»). Plan y tareas en borrador, pendientes de su aprobación.
- 2026-12-18 — plan y tareas aprobados por el propietario («Apruebo el plan»); pasa a en curso.
- 2026-12-18 — cambio del propietario («olvídate de mi PC»): todo se usa y se prueba en la nube. La clave, secreto de Amplify; la comprobación, botón en Cuenta solo para la cuenta propietaria; se prueba primero en preview (hay que recrear su entorno); la sincronización del PC sigue como hoy sin clave.
- 2026-12-18 — el propietario pide mezclar en main y desplegar en producción la comprobación (Historia 1) sin pasar por preview, que no admite más ramas en la cuenta. La variable es la que ya puso el propietario: `GARMIN_PERSONAL_API_KEY` (y `GARMIN_PERSONAL_API_KEY_CADUCA`). La spec sigue en curso: la sincronización mixta y el aviso van después.
- 2026-12-18 — PR #113 mezclada y desplegada en producción (web y puente). La Lambda `garmin-claude-panel` sigue con el código del 16/12: se despliega aparte (`infra/README.md`). Redespliegue de Amplify pedido por el propietario.
