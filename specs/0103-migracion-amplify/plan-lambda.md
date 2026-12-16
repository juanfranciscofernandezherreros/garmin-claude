# Plan técnico de D2: el Python del panel en Lambda (spec 0103)

**Estado**: propuesto, pendiente de aprobación del propietario. Desarrolla los requisitos L1–L10 de
[diseno-lambda.md](diseno-lambda.md) (D2, aprobada el 15/12/2026). Sustituye la Fase 4 (US2, portar a Node) de
[tasks.md](tasks.md); el resto del plan inicial ([plan.md](plan.md)) sigue igual.

## Comprobación de la constitución

| Principio | Cómo se cumple |
|---|---|
| II. Privacidad | Una sola base (la de Amplify), TLS verificado y token temporal no guardado; Lambda sin URL pública, permisos mínimos, sin payloads ni tokens en registros; Garmin solo desde el PC. Hace falta añadir Lambda al principio II (enmienda menor, 7.0.0 → 7.1.0), en el mismo cambio. |
| III. Decide el usuario | Crear recursos en AWS y desplegar, solo con permiso expreso del propietario para cada despliegue. |
| VI. Una interfaz conectada | La misma web de React, ahora también en `/` de Amplify; mismo contrato `docs/openapi-v1.json`. |
| VII. Verificación | Mismas respuestas en local y en Lambda con los mismos datos sintéticos; las 10 pestañas en el navegador. |
| VIII. Git | Commits en `feature/0103-migracion-amplify`; push, PR y merge solo con «pásalo». |

## Comprobaciones previas hechas

- **Runtime**: Lambda ofrece `python3.14` (Amazon Linux 2023) en todas las regiones, también `eu-north-1`. Las
  dependencias de `backend/` (FastAPI, pydantic, pg8000…) caben de sobra en el límite de 250 MB.
- **Token sin la CLI**: `@aws-amplifygen3/db-js` lo pide con `POST https://<región>.oauth.signin.aws/v1/token`,
  firmado con SigV4 (servicio `signin`), `grant_type=client_credentials` y `resource=amplifygen3.amazonaws.com`;
  permisos `signin:CreateOAuth2Token` y `amplifygen3:Connect`. Python lo hace con `botocore` (incluido en el runtime).
- **Cuenta**: ninguna función de Lambda creada; concurrencia de la cuenta, 10 (suficiente para una persona).

## Diseño

### 1. Entrada de Lambda (`backend/app/lambda_handler.py`)
- Adaptador ASGI (Mangum) sobre la misma app de `backend/app/main.py`, sin tocar la lógica de rutas ni cálculos.
- Nuevo modo de despliegue `GARMIN_API_MODO=lambda` en `app/config/settings.py`:
  - `validar_peticion` acepta como host solo el nombre fijo que pone el puente (`garmin-lambda.interno`), y como
    origen el de Amplify configurado; la cabecera `X-Notas` se sigue exigiendo.
  - Sin hilo de calentamiento al arrancar (`main.py`); la caché en memoria se conserva entre invocaciones de la
    misma instancia y se invalida igual que hoy.
  - Rutas que solo funcionan en el PC (sync, plan en Garmin, PDF y sus publicaciones): 503 `sin_sincronizar`
    «Solo desde el PC» (excepción E4), antes de llegar a Garmin, Ollama o subprocesos.
- El modo local no cambia: sin `GARMIN_API_MODO`, todo sigue como hoy.

### 2. Token por SigV4 (`backend/app/repositories/connection.py`)
- En modo `amplify`, si hay `AMPLIFY_DATABASE_HOST` (lo pone el despliegue), el token se pide por SigV4 con las
  credenciales del rol de la función; si no, como hoy con la CLI (el PC).
- Mismas defensas que T042: solo `*.db.amplify.app`, TLS `verify-full`, caché hasta 5 minutos antes de caducar,
  errores sin token ni respuesta del servicio.

### 3. Puente en Amplify (`app/api/v1/[...path]/route.js`)
- Tras comprobar la sesión del propietario (como hoy), invoca la función con el SDK de Lambda
  (`@aws-sdk/client-lambda`) enviando un evento HTTP sin cookie ni cabeceras de sesión: método, ruta, consulta,
  `X-Notas`, `If-None-Match`, `Content-Type` y cuerpo.
- La respuesta se devuelve tal cual (estado, `ETag`, `Content-Type`) con `Cache-Control: private, no-store`.
  Respuestas grandes: la función comprime con gzip y el puente lo indica con `Content-Encoding` (L7).
- Notas, comidas y peso pasan también a Lambda: una sola implementación. Se retiran `backend-node/api.mts`,
  `apuntes.mts`, `garmin.mts`, `sync.mts` y sus pruebas (incluye T044); se conserva `python.mts` si sigue en uso.

### 4. La web en `/` (T009)
- `npm run build` ya compila `frontend/` en `public/panel/`. `/` sirve esa web; sin sesión, enseña el login
  (formulario mínimo con el estilo del panel) y, al entrar, el panel de siempre. Se retira `app/page.jsx`
  provisional y `/api/v1/resumen`.
- El cliente de React ya usa el mismo origen en `https:` (`frontend/src/api/client.ts`); se comprueba que manda la
  cookie (`credentials: 'same-origin'`).

### 5. Infraestructura (`infra/`, AWS SAM)
- `infra/template.yaml`: la función (`python3.14`, arm64, 1024 MB, 30 s), su rol (solo `signin:CreateOAuth2Token`,
  `amplifygen3:Connect` sobre la rama `production` y sus registros, con retención de 14 días) y sin URL pública.
- Permiso de invocación solo para el rol de cómputo de Amplify; variables del relé de Postgres de la rama.
- `infra/README.md`: cómo construir y desplegar (`sam build`, `sam deploy`), siempre con permiso del propietario.

### 6. Verificación
- Pruebas unitarias sin red: entrada de Lambda (evento → respuesta), modo `lambda` de las defensas, rutas del PC en
  503, token por SigV4 con un servicio falso.
- Equivalencia: las mismas peticiones a la API local y a la entrada de Lambda (en local, sin AWS) con la base
  sintética dan respuestas idénticas para las 35 operaciones (salvo E4).
- En AWS, tras el despliegue autorizado: las 10 pestañas en `https://garmin-claude.amplify.app`, escritorio y
  375 px, sin errores de consola; pruebas negativas sin sesión, con otra cuenta y sin `X-Notas`; invocar la
  función directamente sin permiso da `AccessDenied`.

## Fuera de este plan
- Sincronizar con Garmin sigue en el PC (US3, T023–T026).
- Crear la cuenta de acceso en Amplify y enlazarla a `users.id = 1` (T032): solo con permiso del propietario.
