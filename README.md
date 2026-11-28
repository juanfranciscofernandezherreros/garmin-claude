# garmin-claude

Panel personal de entrenamiento construido con datos de Garmin Connect. Descarga tus actividades y tu recuperación, y genera un único `dashboard.html` que se abre sin internet. Los datos y el plan se guardan en Supabase, así que sincronizar y generar necesitan conexión.

## Qué incluye

- **Hoy:** la sesión del día, la próxima carrera, la semana en curso y la recuperación.
- **Resumen:** un análisis del entrenador (`coach.py`) con veredicto, avisos, consejos y los números clave.
- **Agenda:** una tarjeta por día con el plan, lo que hiciste, la recuperación y un resumen escrito, con consejo para el día siguiente.
- **Forma:** VO2 máx., predicciones de carrera, umbral de lactato y peso.
- **Actividad:** lista filtrable de actividades, con detalle de vueltas, zonas de FC, series y clima.
- **Plan:** calendario del plan de entrenamiento y cumplimiento semanal.
- **Nutrición:** calorías y carbohidratos según el tipo de día.

Funciona en escritorio y en móvil, con barra de navegación inferior y tema claro u oscuro.

## Requisitos

- Windows con Python 3.14 (o compatible).
- Una cuenta de Garmin Connect.
- Entorno virtual en `.venv` con la biblioteca `garminconnect`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install garminconnect
```

## Primer uso

1. Inicia sesión una vez para guardar los tokens de Garmin. La contraseña no se guarda.

   ```powershell
   .\.venv\Scripts\python.exe garmin_login.py
   ```

2. Descarga los datos y genera el dashboard.

   ```powershell
   .\.venv\Scripts\python.exe garmin_sync.py --days 90
   .\.venv\Scripts\python.exe garmin_details.py
   .\.venv\Scripts\python.exe build_dashboard.py
   ```

## Uso diario

- **Doble clic en `Actualizar dashboard.bat`:** sincroniza Garmin (lo guarda en Supabase), descarga los detalles nuevos, regenera el dashboard, compila la APK de Android con el mismo dashboard (y la instala si tienes el móvil conectado por USB con la depuración activada), compila también la app nativa en Kotlin y abre el dashboard. Si faltan las herramientas de Android, avisa y sigue. No hace falta Docker.
- **Pesajes a mano:** `python datos_bd.py peso AAAA-MM-DD KG` los apunta (mandan sobre los de Garmin del mismo día); `pesos` los lista y `quitar-peso AAAA-MM-DD` borra uno.
- **Notas:** abre el dashboard con `Abrir dashboard.bat` (deja la ventana abierta) y escribe en la pestaña Notas. No hay que crear ninguna cuenta. Con el fichero suelto o en el móvil no se pueden usar.
- **Solo generar, sin Garmin:** `python build_dashboard.py` regenera el dashboard con los datos que ya tienes. Al terminar lo comprueba solo y avisa si el HTML ha quedado roto.
- **Comprobar a mano:** `python comprobar.py plan` revisa el formato del plan, `python comprobar.py dashboard` revisa el HTML, `python comprobar.py navegador` abre el dashboard en Edge o Chrome sin ventana y pulsa cada pestaña en escritorio, en móvil y en tema oscuro, `python comprobar.py specs` revisa que las specs cerradas estén completas (y las reglas), `python comprobar.py entrenamientos` prueba los scripts de entrenamientos con un Garmin falso, sin tocar tu cuenta, y `python comprobar.py docs` revisa que `docs/ingenieria-inversa.html` siga al día. La generación ya ejecuta `dashboard` y `navegador` al terminar. Necesita Node instalado para la parte de JavaScript y para la del navegador; si falta, avisa y sigue.
- **APK de Android:** está en `apk/` (Cordova). Cada generación copia el dashboard a `apk/www/index.html`, así la web y la app son iguales. Para compilarla sola: `powershell -ExecutionPolicy Bypass -File apk\compilar.ps1` (deja `apk\dist\GarminAPK.apk`). Necesita Node, un JDK 17+ y el SDK de Android; `python comprobar.py apk` comprueba que la app lleva el dashboard actual.
- **App nativa en Kotlin:** está en `android/` (Jetpack Compose), con las pantallas Hoy, Agenda y Plan. Sus datos (`datos.json`) se exportan en cada generación con la misma lógica del plan que el dashboard (`ui/plan.js`). Para compilarla sola: `powershell -ExecutionPolicy Bypass -File android\compilar.ps1` (deja `android\dist\Entrenamientos.apk`). Se instala junto a la de Cordova. `python comprobar.py android` revisa sus datos.
- **`run_sync.bat`:** el mismo proceso, sin ventana ni apertura del navegador. Sirve si algún día quieres programarlo en el Programador de tareas de Windows.
- **Vista local sin caché:** `python serve.py 5180 .` y abre `http://127.0.0.1:5180/dashboard.html`.

## Estructura

| Fichero | Función |
|---|---|
| `garmin_login.py` | Inicio de sesión una vez; guarda solo los tokens. |
| `garmin_sync.py` | Descarga datos diarios, actividades, perfil, báscula, umbral y rendimiento. |
| `garmin_details.py` | Descarga el detalle de cada actividad nueva. |
| `backfill_stats.py` | Rellena histórico de estadísticas, sueño o VFC desde una fecha. |
| `plan_bd.py` | Lee y guarda el plan de entrenamiento (carreras, semanas, series y sesiones por fecha) en Supabase. |
| `build_dashboard.py` | Genera `dashboard.html` a partir de los datos y del plan. |
| `coach.py` | Motor del Resumen. |
| `ui/mobile.css`, `ui/mobile.js` | Estilos y comportamiento móvil; se incrustan en el HTML. |
| `serve.py` | Servidor local sin caché. |
| `comprobar.py` | Comprobación automática del formato del plan, del dashboard (también en un navegador sin ventana) y de las specs. |
| `comprobar_navegador.js` | Lo usa `comprobar.py navegador` para pulsar cada pestaña en Edge o Chrome sin ventana. |
| `scripts/entrenamientos/` | Scripts de referencia para crear entrenamientos en Garmin y enviarlos al reloj. |
| `notas_local.py`, `Abrir dashboard.bat` | Abren el dashboard en el ordenador y guardan las notas. |
| `datos_bd.py` | Guarda y lee en Supabase los datos de Garmin y los pesajes a mano. |
| `.env.example`, `db/esquema_supabase.sql` | Ejemplo de la cadena de conexión y tablas de Supabase. |
| `android/` | App nativa en Kotlin (Compose) con Hoy, Agenda y Plan; `android/compilar.ps1` la compila e instala. |
| `ui/plan.js`, `ui/exportar_app.js` | Lógica del plan común al dashboard y a la app nativa, y su exportación a `datos.json`. |
| `apk/` | APK de Android (Cordova) con el mismo dashboard; `apk/compilar.ps1` la compila e instala. |
| `run_sync.bat` | Ejecución completa sin interacción ni ventana. No está programado. |
| `Actualizar dashboard.bat` | Ejecución completa con doble clic. |

La documentación completa está en [ARQUITECTURA.md](ARQUITECTURA.md). Para una visión visual del proyecto (diagramas, mapa de ficheros, flujo de datos y auditoría del proceso SDD), abre con doble clic [docs/ingenieria-inversa.html](docs/ingenieria-inversa.html): un único HTML sin internet. Se regenera con `python docs/generar.py`.

## Privacidad

Este proyecto maneja datos de salud y entrenamiento. Por eso el repositorio no incluye:

- `.env`: la cadena de conexión a Supabase, donde están tus actividades y mediciones.
- `data/`: los ficheros de antes de la spec 0041; ya no se usan.
- `.garmin_tokens`: credenciales de sesión de Garmin.
- `dashboard.html`: contiene todos tus datos incrustados.
- Los logs (`sync.log`, `sync_output.log`).
- `apk/www/index.html` y la APK compilada (`apk/dist/`): llevan el dashboard con tus datos.
- `android/app/src/main/assets/datos.json` y la app nativa compilada (`android/dist/`).

Mantén el repositorio privado. Si lo compartes, revisa antes que no se cuele nada de lo anterior.

## Limitaciones

- El plan de entrenamiento está en Supabase (tabla `garmin.plan`). Pon en `.env` la línea `SUPABASE_DB_URL=…` (cadena de conexión del proyecto; nunca en `.env.example`). Se consulta y cambia con `python plan_bd.py ver|poner|borrar`; antes de escribir se valida y, si hay un error, no se guarda nada. Cada valor anterior queda en `garmin.plan_historial`. Sin conexión no se puede consultar el plan ni generar el dashboard. Opcional: guarda el certificado de Supabase en `certs/supabase-ca.crt` para que se verifique el servidor. La semana tipo (qué toca cada día) sigue en el código.
- Los scripts de entrenamientos están en [scripts/entrenamientos/](scripts/entrenamientos/README.md) como referencia para crear sesiones nuevas. No tocan Garmin salvo que se ejecuten con `--ejecutar`.
- Las rutas y el entorno están pensados para Windows.
