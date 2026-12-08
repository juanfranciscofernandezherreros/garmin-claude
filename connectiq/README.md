# App del reloj «Plan» (Connect IQ)

App en Monkey C para el **Forerunner 255** (y 255 Music), spec 0059. Funciona sin móvil ni red: los datos van dentro de la app y se renuevan al volver a compilar e instalar.

## Qué enseña

- **Vista rápida** (en la lista de glances): la sesión de hoy, sus km y si está hecha.
- **Al abrir la app**, un menú con:
  - **Hoy:** la sesión del día con sus pasos (los mismos textos que la ficha del dashboard).
  - **Resumen:** el veredicto del entrenador, sus frases, prioridades y lo que hay que vigilar.
  - **Semana:** los días de la semana del plan; al pulsar uno, sus pasos. Al final, «Semana siguiente» (hasta 4 semanas más).
  - **Carreras:** la semana actual (km hechos frente a previstos) y las próximas carreras con los días que faltan.
  - **Forma:** recuperación, pasos, sueño de los últimos 7 días, VO2máx y predicciones.

Cada pantalla termina con «Datos del DD/MM»: lo que enseña es lo de la última vez que se generaron los datos.

Botones: **START** abre, **arriba/abajo** se mueven o desplazan el texto, **BACK** vuelve.

## Cómo se actualizan los datos

`python generar_dashboard.py` (o `Actualizar dashboard.bat`) escribe `resources/jsonData/` a partir de los mismos datos de la app nativa:

| Fichero | Qué lleva |
|---|---|
| `hoy.json` | Para la vista rápida: fecha, título, km, color y hecho de cada día. |
| `sem0.json`…`sem4.json` | La semana actual y las 4 siguientes, con los pasos de cada día. |
| `reloj.json` | Resumen, semana actual, carreras y forma. |

Llevan el plan y datos de salud: **están fuera de git**. No llevan peso ni actividades.

## Requisitos (una sola vez)

1. **Java** 17 o posterior.
2. **SDK de Connect IQ:** descarga el *SDK Manager* desde la web de desarrolladores de Garmin (developer.garmin.com/connect-iq/sdk), inicia sesión con tu cuenta de Garmin, instala el SDK más reciente y, en *Devices*, el **Forerunner 255**. El SDK Manager guarda la ruta en `%APPDATA%\Garmin\ConnectIQ\current-sdk.cfg`, que es donde la busca `compilar.ps1` (o pon la ruta en `$env:CIQ_SDK`).
3. **Clave de desarrollador**, fuera del repositorio:

   ```powershell
   mkdir $env:USERPROFILE\.connectiq
   openssl genrsa -out $env:USERPROFILE\.connectiq\developer_key.pem 4096
   openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -in $env:USERPROFILE\.connectiq\developer_key.pem -out $env:USERPROFILE\.connectiq\developer_key.der
   ```

   Si la guardas en otro sitio, pon la ruta en `$env:CIQ_CLAVE`. Si se pierde, crea otra y vuelve a instalar la app.

## Compilar

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File connectiq\compilar.ps1
```

Deja la app en `connectiq\bin\Plan.prg`. Con `-Probar` abre además el simulador con la app cargada. Con `-Producto fr255m`, para el 255 Music.

Códigos de salida: 0 bien, 3 falta algo (SDK, Java, clave o datos) y 1 error al compilar (detalle en `connectiq\bin\compilar.log`).

## Instalar en el reloj

1. Conecta el reloj al ordenador por USB.
2. En el Explorador de archivos, abre el reloj y entra en `GARMIN\APPS`.
3. Copia ahí `connectiq\bin\Plan.prg` (si ya estaba, sustitúyelo).
4. Desconecta el reloj. La app aparece en la lista de apps y, para verla en las vistas rápidas, añádela desde *Vistas rápidas → Añadir*.

Para que el reloj tenga los datos al día: genera el dashboard, vuelve a compilar y vuelve a copiar el `.prg`.

## Estructura

```
connectiq/
├── manifest.xml        watch-app con vista rápida, fr255 y fr255m, sin permisos
├── monkey.jungle       proyecto para monkeyc
├── compilar.ps1        compila (y con -Probar, abre el simulador)
├── source/
│   ├── App.mc          entrada: menú principal y vista rápida
│   ├── Datos.mc        lee reloj.json y sem0…sem4.json
│   ├── Fechas.mc       fechas AAAA-MM-DD (también en la vista rápida)
│   ├── Pantallas.mc    menús y contenido de Hoy, Resumen, Semana, Carreras y Forma
│   ├── VistaRapida.mc  vista rápida (glance)
│   └── VistaTexto.mc   pantalla de texto con desplazamiento
└── resources/
    ├── datos.xml       declara los JSON de jsonData/
    ├── jsonData/       datos (generados, fuera de git)
    ├── strings/        nombre de la app
    └── drawables/      icono
```

La app no usa la red, no graba actividades y no escribe nada en Garmin Connect.
