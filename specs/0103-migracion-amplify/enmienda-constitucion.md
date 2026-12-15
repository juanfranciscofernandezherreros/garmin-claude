# Propuesta de enmienda de la constitución (spec 0103, T030)

**Estado**: propuesta, pendiente de aprobación del propietario. Hasta que la apruebe, la constitución no se
cambia y no se migran datos reales.

**Versión**: 6.0.0 → 7.0.0 (mayor: cambia el principio II).

**Motivo**: el propietario quiere consultar y editar su panel sin depender del PC (spec 0103) y ha elegido la
opción A (decisión D1, 15/12/2026): la base y el panel en Amplify, y la sincronización con Garmin en el PC. El
principio II prohíbe hoy cualquier base que no sea la local.

## Texto actual (principio II, viñetas 4 y 5)

> - Los datos viven **solo** en el PostgreSQL de este ordenador (spec 0091), esquema `garmin`. La cadena va en
>   `GARMIN_DB_URL` y solo se admite `localhost`, `127.0.0.1` o `::1`: cualquier otro host se rechaza antes de
>   conectar. No hay base remota ni de reserva. […]
> - La API local (`backend/`) solo escucha en `127.0.0.1`, con rutas fijas, valida host, origen y cabecera local,
>   y no registra el texto de las notas ni de las comidas. La interfaz llega a los datos solo por ella.

## Texto propuesto

> - Los datos viven en **una sola** base PostgreSQL, esquema `garmin`, en uno de dos modos que fija `.env`:
>   - **Local** (spec 0091): el PostgreSQL de este ordenador; solo `localhost`, `127.0.0.1` o `::1`, y el
>     servidor de la base no se abre a la red.
>   - **Nube** (spec 0103): la base de Amplify del propietario; solo el host de Amplify configurado, con TLS
>     verificado (`verify-full`) y una credencial temporal que da la CLI de AWS al conectar. La credencial nunca
>     se guarda en `.env`, en código ni en registros, y la identidad de AWS que la pide tiene solo los permisos
>     de conectar a esa base.
>
>   Cualquier otro host se rechaza antes de conectar. No hay base de reserva ni dos bases escribiendo a la vez.
>   La cadena de conexión nunca se muestra. Toda lectura o escritura nueva filtra por `usuario_actual()`.
> - La interfaz llega a los datos solo por la API. En modo local, la API (`backend/`) solo escucha en
>   `127.0.0.1`, con rutas fijas, y valida host, origen y cabecera local. En modo nube, la API de Amplify exige
>   la sesión de la cuenta propietaria (cookie `HttpOnly`, `Secure`, `SameSite=Strict`), la cabecera `X-Notas` y
>   su propio origen; una sesión anónima o de otra cuenta no lee ni escribe nada. Ninguna de las dos registra el
>   texto de las notas ni de las comidas.
> - La sincronización con Garmin y toda escritura en Garmin se hacen **solo desde este ordenador**: las
>   credenciales de Garmin (`.garmin_tokens`) no salen de él.

## Lo que cambia con la enmienda, en el mismo cambio

- `.claude/rules/privacidad.md` y `CLAUDE.md`: el mismo texto (spec 0079: si no coinciden, manda la constitución).
- `backend/app/repositories/connection.py`: modo nube (host permitido, TLS y token de la CLI).
- `comprobar.py`: las comprobaciones de topología y privacidad admiten el modo nube con esas condiciones.

## Lo que no cambia

Ningún dato personal a git, specs ni servicios externos; la contraseña de Garmin no se pide ni se guarda; nada se
escribe en Garmin sin confirmación; el modo local sigue funcionando igual.
