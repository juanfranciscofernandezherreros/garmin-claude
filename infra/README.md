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
   `aws amplifygen3 deploy --app garmin-claude --env production` desde una copia limpia del commit. Desde la spec 0106
   no hace falta: cada merge en `main` despliega producción solo, y una migración ya aplicada no puede cambiar ni un
   byte (tampoco los finales de línea).

## Cuenta de acceso (T032)

Solo entra la cuenta enlazada con `garmin.users.id = 1`: el puente exige `username = 'auth:<id de Amplify>'`. La
contraseña la escribe el propietario en un aviso oculto; no pasa por el chat, ficheros ni registros.

1. Crear el usuario (pide la contraseña sin enseñarla):

   ```powershell
   aws amplifygen3 backend user create --app garmin-claude --env production --email <tu correo> --email-verified
   ```

   La salida da su `id`.

2. Enlazarlo con los datos (sustituye `<id>`):

   ```powershell
   aws amplifygen3 db query --app garmin-claude --env production "UPDATE garmin.users SET username = 'auth:<id>' WHERE id = 1 RETURNING id"
   ```

   Si el `.env` del PC usa `GARMIN_USUARIO`, cambiarlo al mismo valor; sin esa variable, el PC sigue funcionando
   (toma el único usuario).

3. Cerrar los registros, para que nadie más pueda crearse una cuenta: un fichero con
   `{"emailAndPassword": {"enabled": true, "disableSignUp": true}}` y

   ```powershell
   aws amplifygen3 env edit --app garmin-claude --env production --auth-config <fichero>
   ```

   Se aplica en el siguiente despliegue. Los usuarios se siguen creando con el paso 1.

4. Entrar en `https://garmin-claude.amplify.app` con ese correo y contraseña.

Para cambiar la contraseña: `aws amplifygen3 backend user edit`. Para quitar el acceso: `backend user delete`.

## Credenciales de Garmin para sincronizar en producción (spec 0103, D5)

Las pone **el propietario**, nunca un agente. `--secret` las pide en un aviso oculto, así que no quedan en el
historial de la terminal:

```powershell
aws amplifygen3 var set GARMIN_EMAIL --secret --app garmin-claude --env production
aws amplifygen3 var set GARMIN_CLAVE --secret --app garmin-claude --env production
```

Se aplican en el siguiente despliegue de Amplify. El servidor de Amplify las añade al evento de la Lambda **solo** en
`POST /api/v1/sync`, tras comprobar la sesión; la Lambda abre la sesión con Garmin en memoria, sin guardar tokens,
y no las registra. Si faltan, sincronizar responde 503 «Faltan las credenciales de Garmin en producción». Para
quitarlas: `aws amplifygen3 var unset GARMIN_EMAIL` y `GARMIN_CLAVE`.

Si Garmin pide verificación, rechaza el usuario o limita el acceso, la web lo dice con un mensaje fijo y la nube no
vuelve a probar hasta pasados 30 minutos (marca `_freno_sync_nube` en `garmin.metricas`). Un solo sincronizador a
la vez entre el PC y la nube (candado `pg_try_advisory_lock` en la base).

## Conector MCP de producción (spec 0104)

`https://garmin-claude.amplify.app/mcp`: herramientas de **solo lectura** (estado, vistas por pestaña, actividad,
comparar, plan, peso, báscula, notas, comidas, seguimiento y recálculo) para Claude Code y Codex. Pide el token
personal en `Authorization: Bearer`. Sin el secreto en producción responde 503; con un token incorrecto, 401.

1. **Crear el token** (en tu PowerShell; ningún agente lo ve). Lo guarda en tu variable de usuario y lo copia al
   portapapeles:

   ```powershell
   $b = New-Object byte[] 32; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); $t = ($b | ForEach-Object { $_.ToString('x2') }) -join ''; [Environment]::SetEnvironmentVariable('GARMIN_MCP_TOKEN', $t, 'User'); Set-Clipboard $t; Remove-Variable t, b
   ```

2. **Ponerlo en Amplify**: secreto `GARMIN_MCP_TOKEN` del entorno `production` (pegar del portapapeles), como
   `OPENAI_API_KEY`, y volver a desplegar la web. Cierra y abre las terminales para que vean la variable.
3. **Claude Code** (el token no se escribe en la configuración: se lee de la variable al conectar):

   ```powershell
   claude mcp add-json garmin-nube '{"type":"http","url":"https://garmin-claude.amplify.app/mcp","headers":{"Authorization":"Bearer ${GARMIN_MCP_TOKEN}"}}' --scope user
   ```

4. **Codex**, en `~/.codex/config.toml`:

   ```toml
   [mcp_servers.garmin_nube]
   url = "https://garmin-claude.amplify.app/mcp"
   bearer_token_env_var = "GARMIN_MCP_TOKEN"
   ```

Si el token se filtra, crea otro con el paso 1 y cámbialo en Amplify: el anterior deja de valer al desplegar.

## Comprobar

- Las 10 pestañas en `https://garmin-claude.amplify.app`, en escritorio y a 375 px, sin errores de consola.
- Sin sesión, con otra cuenta o sin `X-Notas`: 403. Sincronizar en la nube: 503 «Solo desde el PC».
- `aws lambda invoke` con una identidad sin permiso: `AccessDenied`. La función no tiene URL
  (`aws lambda get-function-url-config` da `ResourceNotFoundException`).

## Volver atrás

`aws amplifygen3 env edit --role-permissions-mode scoped` (y su rol anterior) y `aws cloudformation delete-stack
--stack-name garmin-claude-panel`. Los datos no se tocan: están en la base de Amplify.

## Acceso multiusuario (spec 0106): registro abierto, panel de terceros cerrado

Por decisión del propietario (18/12), el **registro está abierto por defecto**; en producción, en cuanto se integre la
rama. Lo que usa la Lambda para cuentas nuevas sigue cerrado hasta la evidencia de coste
(`specs/0106-amplify-multiusuario/costes.md`):

- **Proveedor**: `amplify.jsonc` deja `disableSignUp: false`, verificación de correo obligatoria y sin otros métodos.
- **Base**: `garmin.admision_cuenta` con `interruptor = true` (altas, con el tope `limites.cuentas`; lo pone
  `migrations/20261218080000_altas_abiertas.sql`) y `limites.operaciones_publicas = false` (ninguna cuenta ordinaria
  invoca la Lambda). Sin `limites.evidencia_hasta` vigente tampoco.
- **Lambda pública**: `HabilitarPublico=no` en la plantilla; sin `GARMIN_LAMBDA_PANEL_PUBLICO` en Amplify, el BFF no
  invoca nada para una cuenta ordinaria (nunca usa la función del propietario para ella).

### Cerrar todo de inmediato (interruptor)

Sin pasos de pago ni cambios de plan. Las cuentas ya creadas conservan sus datos; el propietario sigue entrando.

```powershell
aws amplifygen3 db query --app garmin-claude --env production "UPDATE garmin.admision_cuenta SET interruptor = false, limites = limites || '{\"operaciones_publicas\": false}', version = version + 1, actualizado = now() RETURNING version"
```

Y, en el proveedor, `disableSignUp: true` (ver «Cuenta de acceso», paso 3). Quitar `GARMIN_LAMBDA_PANEL_PUBLICO` de las
variables de Amplify corta también las invocaciones aunque la base no respondiera.

### Informe sin datos personales

```powershell
aws amplifygen3 db query --app garmin-claude --env production "SELECT * FROM garmin.informe_operativo()"
```

Da recuentos: cuentas ordinarias, suspendidas o borrando, supresiones pendientes, invocaciones públicas y del
propietario en el mes UTC, correos de hoy y tamaño del esquema. Nunca correos, IP ni identificadores. Los registros de
la Lambda ocultan correos, IP y cadenas de conexión (`backend/app/config/logging.py`). Las alertas de AWS Budgets
avisan con retraso y **no** impiden facturar: el corte es el interruptor.

### Abrir (solo con autorización expresa)

1. Evidencia de coste vigente del propietario: `limites.evidencia_hasta` con la fecha hasta la que vale (si caduca,
   todo vuelve a cerrarse solo).
2. `HabilitarPublico=si` y `GARMIN_LAMBDA_PANEL_PUBLICO=garmin-claude-panel-publico` (15 s, concurrencia reservada 4).
3. `limites.operaciones_publicas = true` y, para altas, `interruptor = true` y `disableSignUp: false`.
4. Topes iniciales (propuestos en `costes.md`): 10 cuentas, 4 000 invocaciones públicas al mes, 400 por cuenta,
   10 por minuto, 2 en curso por cuenta y 4 en total, 20 correos al día y 5 intentos cada 15 minutos.
