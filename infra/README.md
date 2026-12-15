# infra/: la Lambda del panel (spec 0103, D2)

El Python de `backend/` corre en una Lambda **privada** (`garmin-claude-panel`): sin URL pública ni API Gateway.
Solo la invoca el servidor de Amplify, después de comprobar la sesión de la cuenta propietaria
(`app/api/v1/[...path]/route.js`). Sincronizar y escribir en Garmin siguen solo en el PC.

| Fichero | Qué es |
|---|---|
| `template.yaml` | Plantilla (CloudFormation con la transformación de SAM): función, su rol, su grupo de registros y el rol del servidor de Amplify |
| `construir.py` | Deja el paquete en `infra/build/paquete` (no va a git): `backend/app` y solo FastAPI, pydantic y pg8000, con los hashes de `backend/requirements.lock` |

## Permisos (mínimo privilegio)

- **Rol de la función** (`RolPanel`): escribir en su grupo de registros (14 días), `signin:CreateOAuth2Token` para
  la audiencia de Amplify y `amplifygen3:Connect` solo sobre la rama de producción. Nada más.
- **Rol del servidor de Amplify** (`RolAmplify`): lo mismo que la política acotada que Amplify le da hoy, más
  `lambda:InvokeFunction` solo sobre esta función. Amplify solo deja invocar otros servicios en modo de permisos
  `full`, y el rol que crea para ese modo tiene `PowerUserAccess`; por eso se le da este rol en su lugar.

## Desplegar (solo con permiso del propietario)

Desde la carpeta del proyecto, con la sesión de AWS iniciada (`aws login`). Los valores de los parámetros salen de
`aws amplifygen3 deployment get` del despliegue activo de producción (variables `AMPLIFY_*`); no se copian aquí.

1. Paquete:

   ```powershell
   .\.venv\Scripts\python.exe infra\construir.py
   ```

2. Subir el código a un bucket de S3 propio y preparar la plantilla (el paquete pasa de 50 MB sin comprimir):

   ```powershell
   aws cloudformation package --template-file infra\template.yaml --s3-bucket <bucket> --output-template-file infra\build\empaquetado.yaml
   ```

3. Crear o actualizar la pila:

   ```powershell
   aws cloudformation deploy --template-file infra\build\empaquetado.yaml --stack-name garmin-claude-panel --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND --parameter-overrides RamaArn=<rama> EntornoArn=<entorno> HostBase=<host>
   ```

4. Dar a Amplify su rol y el nombre de la función, y volver a desplegar la web:

   ```powershell
   aws amplifygen3 env edit --app garmin-claude --env production --role-arn <RolServidorAmplify> --role-permissions-mode full
   ```

   Variable `GARMIN_LAMBDA_PANEL=garmin-claude-panel` en el entorno de producción (`aws amplifygen3 var`), y después
   `aws amplifygen3 deploy --app garmin-claude --env production` desde una copia limpia del commit.

## Comprobar

- Las 10 pestañas en `https://garmin-claude.amplify.app`, en escritorio y a 375 px, sin errores de consola.
- Sin sesión, con otra cuenta o sin `X-Notas`: 403. Sincronizar en la nube: 503 «Solo desde el PC».
- `aws lambda invoke` con una identidad sin permiso: `AccessDenied`. La función no tiene URL
  (`aws lambda get-function-url-config` da `ResourceNotFoundException`).

## Volver atrás

`aws amplifygen3 env edit --role-permissions-mode scoped` (y su rol anterior) y `aws cloudformation delete-stack
--stack-name garmin-claude-panel`. Los datos no se tocan: están en la base de Amplify.
