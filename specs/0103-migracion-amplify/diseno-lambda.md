# Propuesta D2: el Python del panel en AWS Lambda (spec 0103)

**Estado**: aprobada por el propietario el 15/12/2026 (decisión D2). Plan en [plan-lambda.md](plan-lambda.md).

**Motivo**: Amplify solo ejecuta aplicaciones de JavaScript (Next.js y similares). El panel necesita 23 rutas que
calcula el Python de `backend/` (unas 5.600 líneas de servicios y cálculos). Portarlas a Node (US2) es largo y
arriesga diferencias de resultado. Con D2, la nube ejecuta **el mismo Python**, sin reescribirlo, y el panel
completo funciona sin el PC.

## Esquema

```
Navegador ──► Amplify (Next.js): login, cookie __Host-garmin, web de React en /
                  │  sesión del propietario comprobada; invocación privada con IAM
                  ▼
              Lambda (Python, backend/ tal cual + adaptador ASGI)
                  │  TLS verificado + token temporal del relé de Postgres
                  ▼
              Base de Amplify (esquema garmin)
```

## Requisitos

| ID | Requisito |
|---|---|
| L1 | La función **no tiene URL pública** (sin Function URL ni API Gateway). Solo la invoca el rol de cómputo de Amplify, con `lambda:InvokeFunction` sobre esa función y nada más. |
| L2 | Amplify comprueba la sesión del propietario (como hoy en `route.js`) **antes** de invocar. A Lambda le llega la petición sin la cookie ni cabeceras de sesión; el usuario sale de la configuración (`user_id` 1), nunca de la petición. |
| L3 | El código es `backend/app` sin cambios de lógica. Solo se añade una entrada para Lambda (adaptador ASGI, p. ej. Mangum) y la forma de pedir el token en modo `amplify`. |
| L4 | El token de la base se pide **desde Python sin la CLI**: `POST https://<región>.oauth.signin.aws/v1/token` firmado con SigV4 (servicio `signin`) con `grant_type=client_credentials` y `resource=amplifygen3.amazonaws.com`, igual que `@aws-amplifygen3/db-js`. Usuario `amplify_admin`, host, puerto y base del relé (`AMPLIFY_DATABASE_HOST`, `_PORT`, `_NAME`). TLS verificado y solo `*.db.amplify.app`, como en T042. El token no se guarda ni se registra. |
| L5 | El rol de la función tiene solo `signin:CreateOAuth2Token`, `amplifygen3:Connect` sobre la rama `production` y escribir sus registros; con D5, como mucho, leer las credenciales de Garmin de producción según la forma que apruebe el plan. Ningún otro permiso. |
| L6 | Sincronizar funciona también en la nube (D5): la función ejecuta la misma sincronización que el PC (`garmin_sync.py` y `garmin_details.py`, sin argumentos de la petición ni `--borrar-eliminadas`), con el usuario y la contraseña de Garmin de las variables de producción, sin guardar los tokens y sin reintentar en bucle si Garmin pide verificación o bloquea. Escribir en Garmin, el plan en Garmin y el PDF siguen **solo en el PC** (excepción E4): en la nube responden 503 «Solo desde el PC». `.garmin_tokens` no sale del PC. |
| L7 | Respuestas de hasta 6 MB (límite de Lambda): `/dashboard` pesa unos 4,1 MB y se envía comprimida. Si una respuesta se acercara al límite, se para y se avisa. |
| L8 | Mismas defensas que hoy: `X-Notas: 1`, origen propio, errores con la forma `ApiError` y sin payloads, tokens ni cadena de conexión en los registros. |
| L9 | Infraestructura como código en el repositorio (`infra/`, SAM o CDK): función, rol y permiso de invocación se crean y actualizan con una orden, siempre igual. Despliegue solo con permiso del propietario. |
| L10 | Coste dentro de la capa gratuita de Lambda para el uso de una persona (1 M de peticiones y 400.000 GB-s al mes). Se comprueba en la consola antes de crear la función. |

## Qué cambia en las tareas

- **US2 (T014–T022, portar a Node)**: se sustituye por la invocación a Lambda. Notas, comidas y peso pueden quedarse
  en Node (ya están portados y probados) o pasar a Lambda; la propuesta es pasarlas a Lambda para tener una sola
  implementación.
- **T009**: la web de React en `/` de Amplify, con el login integrado.
- **Nuevas**: entrada Lambda y token por SigV4 (L3, L4) con pruebas sin red; plantilla `infra/` (L1, L5, L9);
  puente en `route.js` (L2, L8); despliegue y prueba de equivalencia local frente a nube con los mismos datos.

## Riesgos

- **Python 3.14**: si Lambda no ofrece ese runtime, se empaqueta como imagen de contenedor (ECR).
- **Arranque en frío**: la primera petición tras un rato parado tardará más; límite de 30 s y 1 GB de memoria.
- **Dos piezas en AWS** (Amplify y Lambda) en lugar de una: más que mantener.
- **Enmienda**: la constitución 7.0.0 no nombra Lambda; si se aprueba D2, se añade al principio II en el mismo cambio.
