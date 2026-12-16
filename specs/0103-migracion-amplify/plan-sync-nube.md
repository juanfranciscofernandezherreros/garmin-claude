# Plan técnico: sincronizar Garmin en producción (D5)

**Spec**: [spec.md](spec.md) (D5) | **Diseño**: [diseno-lambda.md](diseno-lambda.md) (L5, L6) | **Estado**: aprobado con B (16/12/2026, «Apruebo el plan con B»)

Añade a US3 las tareas T055–T064; T023–T026 siguen, porque el PC también sincroniza. Escribir en Garmin, el plan en Garmin y el PDF siguen solo
en el PC (E4). Ninguna prueba toca Garmin real salvo la prueba controlada T062, que lanza el propietario.

## Cómo sincroniza hoy el PC

`POST /api/v1/sync` → `Sincronizador` (un candado en memoria, 10 min como máximo) → `sync_runner` lanza
`garmin_sync.py` y `garmin_details.py` como procesos aparte → `garmin_client.conectar()` abre la sesión con
`.garmin_tokens` → `sync_service.sincronizar()` y `completar_detalles()` guardan con *upsert* y pausas de 0,3 s.
Los errores se traducen a mensajes fijos (`motivo()`), sin la salida de error.

## Decisión que toma el propietario al aprobar: dónde van las credenciales

| | A. Variables de la propia Lambda | B. Variables secretas de Amplify (**recomendada**) |
|---|---|---|
| Dónde las pone | Consola de Lambda o una orden | `aws amplifygen3 var set GARMIN_EMAIL --secret` y `GARMIN_CLAVE --secret`, en producción: «las variables de entorno en Amplify» |
| Cómo llegan | La Lambda las lee de su entorno | El servidor de Amplify las añade al evento **solo** al invocar `POST /sync`, tras comprobar la sesión |
| Problema | La plantilla de CloudFormation define el entorno de la función: cada despliegue de `infra/` las **borraría**, salvo pasarlas como parámetros `NoEcho`, y entonces la contraseña pasa por la orden de despliegue | Viajan dentro de la invocación (cifrada en tránsito, sin registro del contenido) en cada sincronización |
| Quién las ve | Quien abra la consola de Lambda | Nadie en claro: Amplify las guarda como secreto |

Al estudiarlo, la A choca con el despliegue de la plantilla, por eso cambia la recomendación a la B. Las enmiendas
de D5 valen igual para las dos.

## Diseño (con B)

1. **Puente** (`app/api/v1/[...path]/route.js`): solo para `POST /api/v1/sync` añade al evento
   `credenciales_garmin: {email, clave}` desde `process.env`. Ninguna otra ruta las lleva. Si faltan, 503 fijo
   «Faltan las credenciales de Garmin en producción».
2. **Lambda** (`lambda_handler.py`): saca `credenciales_garmin` del evento **antes** de construir la petición ASGI
   (nunca llegan a FastAPI ni a cabeceras) y las deja en una variable de contexto que solo lee la sincronización.
   El evento nunca se registra. `solo_desde_el_pc()` deja de incluir `/api/v1/sync`.
3. **Sincronizar en proceso**: en Lambda no hay procesos aparte. Nuevo `SincronizadorNube` que llama a
   `sync_service.sincronizar()` y `completar_detalles()` en el mismo proceso, con la misma política fija (sin
   argumentos de la petición, `borrar=False`) y los mismos mensajes de `motivo()`.
4. **Sesión con Garmin**: `garmin_client.conectar_con_clave(email, clave)` con `garminconnect` sin guardar tokens:
   sin `tokenstore`; si la librería escribe algo, en un directorio de `/tmp` que se borra al terminar. Sin
   `prompt_mfa`: si Garmin pide MFA o captcha, error fijo «Garmin pide verificación: entra una vez desde el PC o
   en la web de Garmin y vuelve a intentarlo»; con 429 o bloqueo, «Garmin ha limitado el acceso; espera antes de
   volver a intentarlo». **Sin reintentos**.
5. **Un solo sincronizador a la vez entre PC y nube**: `pg_try_advisory_lock` en la base común al empezar (también
   en el PC). Si está cogido, 409 «Ya se está sincronizando». Se suelta al terminar o al cerrarse la conexión.
6. **Freno ante bloqueos**: tras un fallo de autenticación o de límite, la nube no vuelve a intentar el login
   hasta pasados 30 min (marca en la base, sin datos personales), y la web lo dice.
7. **Tiempo**: la función sube de 30 s a 600 s (como el límite del PC). Hay que comprobar el tiempo máximo de una
   petición del servidor de Amplify (T055). Si es menor que una sincronización, `POST /sync` invoca la Lambda en
   asíncrono, responde 202 «Sincronizando» y la web lo sigue con `/estado` (que ya lleva `sync`). Si no, síncrono
   como hoy.
8. **Paquete**: `garminconnect`, `curl-cffi` (hay binario `manylinux2014_aarch64` comprobado), `requests`,
   `ua-generator` y sus dependencias, con hash desde `requirements.lock`. La función pasa a 512–1024 MB.
9. **Permisos**: el rol de la Lambda no cambia con B (L5). Con A, tampoco: las variables no necesitan permisos.

## Riesgos y cómo se tratan

| Riesgo | Tratamiento |
|---|---|
| Garmin bloquea las IP de AWS o pide MFA o captcha (API no oficial) | Prueba controlada T062 antes de anunciar nada; errores fijos; sin reintentos; freno de 30 min |
| La cuenta de Garmin se bloquea por logins repetidos | Un login por sincronización, solo al pulsar el botón; freno tras el primer fallo |
| La sincronización pasa de 15 min | Hoy unos 40 s más los detalles; límite de 600 s y los detalles siguen en la siguiente (son idempotentes) |
| PC y nube a la vez | Candado en la base (punto 5) |
| La contraseña acaba en un registro | El evento no se registra; pruebas que fallan si aparece en registros, errores o respuestas (T058) |

## Tareas (se añaden a US3)

- [X] T055 Comprobar el tiempo máximo de una petición del servidor de Amplify y elegir síncrono o asíncrono (punto 7). Amplify no documenta ese límite: se queda **síncrono** (la web no cambia). Si la petición se corta antes, la Lambda termina igual la sincronización; se mide en T062 y, si hace falta, se pasa a asíncrono.
- [X] T056 `lambda_handler.py`: sacar `credenciales_garmin` del evento a una variable de contexto; quitar `/sync` de `solo_desde_el_pc()`; pruebas.
- [X] T057 `SincronizadorNube` y `garmin_client.conectar_con_clave()` sin guardar tokens; errores fijos sin reintentos; freno de 30 min; pruebas con dobles.
- [X] T058 Pruebas de privacidad: la contraseña y el correo de prueba no aparecen en registros, errores, respuestas ni ficheros de `/tmp`.
- [X] T059 Candado `pg_try_advisory_lock` en la base para el PC y la nube; pruebas.
- [X] T060 Puente: credenciales solo en `POST /sync`; 503 si faltan; asíncrono si T055 lo pide (y su seguimiento en la web).
- [X] T061 `infra/`: dependencias de Garmin en `construir.py`, tiempo y memoria de la función; README con la orden para que el propietario ponga las variables.
- [ ] T062 Despliegue (con permiso) y **prueba controlada** que lanza el propietario: una sincronización desde la web, mirando registros sin datos.
- [ ] T063 Si Garmin bloquea o pide verificación en T062: parar, registrarlo y volver a la spec con el propietario.
- [ ] T064 Documentar en `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md` y `infra/README.md`.
