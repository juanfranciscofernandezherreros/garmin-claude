# garmin-claude

Panel personal de entrenamiento construido con datos de Garmin Connect. Descarga tus actividades y tu recuperación, y genera un único `dashboard.html` que se abre sin internet. Los datos y el plan se guardan en Supabase, así que sincronizar y generar necesitan conexión.

## Qué incluye

- **Hoy:** la sesión del día, la próxima carrera, la semana en curso y la recuperación.
- **Resumen:** un análisis del entrenador (`coach.py`) con veredicto, avisos, consejos y los números clave.
- **Agenda:** una tarjeta por día con el plan, lo que hiciste, la recuperación y un resumen escrito, con consejo para el día siguiente.
- **Forma:** zapatillas y su desgaste, estado de entrenamiento y equilibrio de carga de Garmin, VO2 máx., predicciones de carrera, umbral de lactato y peso.
- **Actividad:** lista filtrable de actividades, con detalle de vueltas, zonas de FC, series y clima.
- **Plan:** calendario del plan de entrenamiento y cumplimiento semanal.
- **Artículos:** explicaciones del plan para releer, como «Los cuatro entrenamientos clave». Se piden a Claude.
- **Nutrición:** calendario para ver qué comer cada día, calorías y carbohidratos según el tipo de día y menús de ejemplo.
- **Mi agenda de comidas:** en Nutrición, apunta lo que comes cada día, corrígelo y consulta días anteriores (se usa en el ordenador).
- **Notas:** agenda de notas por fecha (se usa en el ordenador).
- **Peso:** lo que marca la báscula (peso, grasa, agua, músculo, grasa visceral y demás), con la diferencia respecto a la medición anterior, gráficas e historial. Se revisa los lunes.

Funciona en escritorio y en móvil, con barra de navegación inferior y tema claro u oscuro.

## Cómo arrancarlo y tenerlo al día

**Cada día, una sola cosa: doble clic en `Actualizar dashboard.bat`** (o pídeselo a Claude con `/dashboard-al-dia`, que además trae el código y no compila las apps). Lo mismo que el skill, sin Claude: `.\.venv\Scripts\python.exe dashboard_al_dia.py` (`--solo-regenerar` para no sincronizar). Necesitas internet. No hace falta Docker.

Hace esto, en orden:

1. Descarga de Garmin lo que falte desde la última vez y lo guarda en Supabase.
2. Descarga el detalle de las actividades nuevas.
3. Genera una copia del dashboard y comprueba que se ve bien.
4. Compila la app de Android y la app nativa. Si tienes el móvil conectado por USB con la depuración activada, las instala. Si falta algo para compilarlas, avisa y sigue.
5. Abre el dashboard en el navegador, junto con una ventana negra.

**Mientras esa ventana negra esté abierta, el dashboard se lee de Supabase cada vez que recargas la página** (`http://127.0.0.1:5182`). Un cambio del plan, una nota o un pesaje se ven con solo recargar, sin generar nada; los datos nuevos de Garmin sí necesitan sincronizar: para eso está el botón redondo azul de abajo a la derecha, **«Sincronizar con Garmin»**, que trae lo último de Garmin y vuelve a pintar la página (tarda un minuto, más o menos). Al pie hay un enlace «Volver a leer» por si quieres forzar la lectura sin sincronizar. Cuando termines, cierra la ventana.

### Qué usar en cada caso

| Quiero… | Haz esto |
|---|---|
| Ver mis datos de hoy (por ejemplo, después de entrenar) | Primero sincroniza el reloj con Garmin Connect. Después, con el dashboard abierto, pulsa el botón azul de abajo a la derecha, «Sincronizar con Garmin» (o doble clic en `Actualizar dashboard.bat`, que además prepara las apps). |
| Solo abrir el dashboard, sin descargar nada | Doble clic en `Abrir dashboard.bat`. |
| Saber si vas bien para tu objetivo de la media | Dile a Claude: «haz la revisión de la media». Sincroniza, te pregunta lo que falte y te da una recomendación. |
| Saber si alguna pestaña dice algo que no cuadra | Dile a Claude: «revisa todas las pestañas». Las lee todas y te dice qué no cuadra, sin cambiar nada. |
| Ver en tu dashboard un cambio que ha hecho Claude | Dile a Claude: «pásalo». Lo sube a main, pone al día tu carpeta y reinicia el dashboard. |
| El dashboard avisa de contradicciones o de que se ha actualizado | El primer aviso dice qué semana o día no cuadra: pídele a Claude que lo corrija. Con el segundo, cierra la ventana y vuelve a abrir `Abrir dashboard.bat`. |
| Apuntar una nota | Ábrelo como arriba y usa la pestaña **Notas**. |
| Cambiar el plan | Díselo a Claude y recarga el dashboard. Para llevarlo a las apps, ejecuta `Actualizar dashboard.bat`. |
| Ver o probar la API del programa local | Con el dashboard abierto, entra en `http://127.0.0.1:5182/api/docs` (Swagger). Las pruebas usan tus notas reales. |
| Apuntar la báscula (los lunes) | `.\.venv\Scripts\python.exe datos_bd.py bascula AAAA-MM-DD peso=… grasa=… agua=…` (o dictárselo a Claude) y después `Actualizar dashboard.bat`. |
| Apuntar un pesaje a mano | `.\.venv\Scripts\python.exe datos_bd.py peso AAAA-MM-DD KG` y después `Actualizar dashboard.bat`. |

Abre siempre el dashboard con uno de esos dos ficheros. Si abres `dashboard.html` directamente, verás la copia de la última vez que se generó y la pestaña Notas no funcionará. Las apps del móvil también llevan esa copia.

### Primera vez (o en otro ordenador)

Necesitas Windows, Python 3.14 (o compatible), Git, una cuenta de Garmin Connect y el proyecto de Supabase. Para compilar las apps, además, Node, un JDK 17 o posterior y el SDK de Android. Los comandos se ejecutan dentro de la carpeta del proyecto.

1. Crea el entorno de Python:

   ```powershell
   python -m venv .venv
   ```

   ```powershell
   .\.venv\Scripts\python.exe -m pip install garminconnect pg8000
   ```

2. Si **no** tienes ya un fichero `.env`, créalo a partir del ejemplo:

   ```powershell
   Copy-Item .env.example .env
   ```

   Ábrelo y pon en `SUPABASE_DB_URL` la cadena de conexión real: en el panel de Supabase, botón **Connect**, sustituyendo la contraseña. Escríbela solo en `.env`, nunca en `.env.example`.

3. Inicia sesión una vez en Garmin. La contraseña no se guarda, solo la sesión:

   ```powershell
   .\.venv\Scripts\python.exe garmin_login.py
   ```

4. Doble clic en `Actualizar dashboard.bat`. Si la base de datos está vacía, la primera vez descarga 90 días. Para traer desde una fecha concreta:

   ```powershell
   .\.venv\Scripts\python.exe garmin_sync.py --since 2026-06-01
   ```

La sincronización también recoge lo que cambia (últimos 30 días de actividades; las de los últimos 7 se vuelven a bajar enteras siempre) y los datos diarios que faltaban. Si una actividad ya no está en Garmin, solo avisa. Para borrarla también del dashboard, después de revisar el aviso:

```powershell
.\.venv\Scripts\python.exe garmin_sync.py --borrar-eliminadas
```

### Si algo falla

| Mensaje o síntoma | Qué hacer |
|---|---|
| `No se puede conectar con Supabase` | Comprueba internet, que el proyecto no esté pausado en el panel de Supabase y la cadena de `.env`. |
| `falta SUPABASE_DB_URL en .env` | Repite el paso 2 de «Primera vez». |
| `No hay tokens` o error al entrar en Garmin | Ejecuta otra vez `garmin_login.py`. |
| Falta la actividad de hoy | Sincroniza el reloj con Garmin Connect y vuelve a ejecutar `Actualizar dashboard.bat`. |
| La pestaña Notas dice que no puede guardar | Abre el dashboard con `Abrir dashboard.bat` y deja su ventana abierta. |
| El dashboard se ve como antes de un cambio del programa | Cierra la ventana negra y vuelve a abrir el dashboard. |
| `El puerto 5182 ya está en uso` | Normalmente el dashboard ya está abierto. Si acabas de actualizar el programa, cierra la ventana anterior y vuelve a abrirlo. |
| Git rechaza un commit o un push («Commit rechazado», «Push rechazado») | Es la política de Git (spec 0080): crea la rama del cambio desde `main` o escribe el mensaje como `tipo(NNNN): descripción`, según diga el aviso. Nunca `--no-verify`. |

El detalle de cada fallo queda en `sync.log`.

## Backend y frontend separados (spec 0089)

El código está repartido en `backend/` (cálculos, base, Garmin y API local) y `frontend/` (la página). Para ti no cambia nada: se abre y se actualiza igual.

La web nueva, que pide los datos a la API, se prueba así (cierra antes el dashboard abierto):

```powershell
$env:GARMIN_LEGACY_DASHBOARD = "0"; .\.venv\Scripts\python.exe notas_local.py --abrir
```

Abre `http://127.0.0.1:5180`; la documentación de la API está en `http://127.0.0.1:5182/api/v1/docs`. Para volver a la de siempre, cierra la ventana y abre `Abrir dashboard.bat` en una sin esa variable. Instalar o actualizar sus dependencias: `.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock`.

## Otras tareas

- **Báscula (spec 0060):** `python datos_bd.py bascula AAAA-MM-DD campo=valor …` apunta o corrige una medición (campos: `peso`, `puntuacion`, `grasa`, `grasa_perder`, `agua`, `visceral`, `osea`, `musculo`, `proteina`, `basal`, `edad`); el peso se apunta también como pesaje a mano. `basculas` las lista y `quitar-bascula AAAA-MM-DD` borra una.
- **Pesajes a mano:** `python datos_bd.py peso AAAA-MM-DD KG` los apunta (mandan sobre los de Garmin del mismo día); `pesos` los lista y `quitar-peso AAAA-MM-DD` borra uno.
- **Notas:** abre el dashboard con `Abrir dashboard.bat` (deja la ventana abierta) y escribe en la pestaña Notas. No hay que crear ninguna cuenta. Con el fichero suelto o en el móvil no se pueden usar.
- **Solo generar, sin Garmin:** `.\.venv\Scripts\python.exe build_dashboard.py` regenera el dashboard con los datos que ya hay en Supabase (necesita internet). Al terminar lo comprueba solo y avisa si el HTML ha quedado roto.
- **Comprobar a mano:** `python comprobar.py plan` revisa el formato del plan, `python comprobar.py dashboard` revisa el HTML, `python comprobar.py navegador` abre el dashboard en Edge o Chrome sin ventana y pulsa cada pestaña en escritorio, en móvil y en tema oscuro, `python comprobar.py specs` revisa que las specs cerradas estén completas (y las reglas), `python comprobar.py entrenamientos` prueba los scripts de entrenamientos con un Garmin falso, sin tocar tu cuenta, y `python comprobar.py docs` revisa que `docs/ingenieria-inversa.html` siga al día. La generación ya ejecuta `dashboard` y `navegador` al terminar. Necesita Node instalado para la parte de JavaScript y para la del navegador; si falta, avisa y sigue.
- **Integración continua (spec 0085):** cada PR contra `main` ejecuta en GitHub el workflow «CI», con el check **CI / calidad obligatoria**: la misma matriz que `python comprobar.py ci` en tu ordenador. Cada comprobación sale `OK`, `ERROR` u `OMITIDA`, y el check solo pasa si todas las obligatorias están en `OK`; las que necesitan Supabase, el dashboard generado o el navegador se omiten con su motivo. No usa credenciales ni tus datos. El resumen está en la pestaña «Checks» de la PR. Pasar el check no mezcla nada: el «pásalo» sigue siendo tuyo.
- **APK de Android:** está en `apk/` (Cordova). Cada generación copia el dashboard a `apk/www/index.html`, así la web y la app son iguales. Para compilarla sola: `powershell -ExecutionPolicy Bypass -File apk\compilar.ps1` (deja `apk\dist\GarminAPK.apk`). Necesita Node, un JDK 17+ y el SDK de Android; `python comprobar.py apk` comprueba que la app lleva el dashboard actual.
- **App nativa en Kotlin:** está en `android/` (Jetpack Compose), con las pantallas Hoy, Agenda y Plan. Sus datos (`datos.json`) se exportan en cada generación con la misma lógica del plan que el dashboard (`ui/plan.js`). Para compilarla sola: `powershell -ExecutionPolicy Bypass -File android\compilar.ps1` (deja `android\dist\Entrenamientos.apk`). Se instala junto a la de Cordova. `python comprobar.py android` revisa sus datos.
- **App del reloj (Forerunner 255):** está en `connectiq/` (Monkey C, Connect IQ). Enseña en el reloj la sesión de hoy (también en las vistas rápidas), el Resumen, la semana del plan con los pasos, las carreras y la forma, sin móvil ni red. Cada generación deja sus datos en `connectiq/resources/jsonData/`; no se compila sola. Para compilarla, cuando quieras: `powershell -ExecutionPolicy Bypass -File connectiq\compilar.ps1` (deja `connectiq\bin\Plan.prg`, que se copia a `GARMIN\APPS` del reloj por USB). Necesita Java, el SDK de Connect IQ y una clave de desarrollador; los pasos están en [connectiq/README.md](connectiq/README.md). `python comprobar.py connectiq` revisa la app y sus datos.
- **`run_sync.bat`:** el mismo proceso, sin ventana ni apertura del navegador. Sirve si algún día quieres programarlo en el Programador de tareas de Windows.
- **Dos agentes (spec 0082 y 0084):** Codex analiza y prepara la spec, el plan y las tareas (`$speckit-specify`, `$speckit-plan`, `$speckit-tasks`, `$speckit-analyze`) y Claude Code los implementa (`/speckit-implement`); tú apruebas la spec, el plan y el «pásalo». Para pasar de uno a otro, se versiona `handoff.md` y se ejecuta `comprobar.py transferencia <handoff.md>` antes de editar. Las instrucciones comunes están en [AGENTS.md](AGENTS.md). Sin Codex, todo sigue funcionando solo con Claude Code, como hasta ahora.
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
| `backend/` | Cálculos, base de datos, Garmin y API local (spec 0089). |
| `frontend/` | La página: pinta lo que calcula el backend; `frontend/ensamblar.py` la monta. |
| `serve.py` | Servidor local sin caché. |
| `comprobar.py` | Comprobación automática del formato del plan, del dashboard (también en un navegador sin ventana) y de las specs. |
| `comprobar_navegador.js` | Lo usa `comprobar.py navegador` para pulsar cada pestaña en Edge o Chrome sin ventana. |
| `scripts/entrenamientos/` | Scripts de referencia para crear entrenamientos en Garmin y enviarlos al reloj. |
| `notas_local.py`, `Abrir dashboard.bat` | Abren el dashboard en el ordenador, al día con Supabase, y guardan las notas. |
| `docs/openapi.json`, `ui/vendor/swagger-ui/` | Descripción OpenAPI de la API local y la copia de Swagger UI que la muestra en `api/docs`. |
| `datos_dashboard.py` | Calcula los datos del dashboard desde Supabase. |
| `datos_bd.py` | Guarda y lee en Supabase los datos de Garmin y los pesajes a mano. |
| `.env.example`, `db/esquema_supabase.sql` | Ejemplo de la cadena de conexión y tablas de Supabase. |
| `db/0057_usuarios.sql`, `db/0057_deshacer.sql` | Paso a datos por usuario (spec 0057) y vuelta atrás. |
| `android/` | App nativa en Kotlin (Compose) con Hoy, Agenda y Plan; `android/compilar.ps1` la compila e instala. |
| `ui/plan.js`, `ui/exportar_app.js` | Lógica del plan común al dashboard y a la app nativa, y su exportación a `datos.json`. |
| `connectiq/` | App del reloj (Connect IQ) para el Forerunner 255; `connectiq/compilar.ps1` la compila a mano. |
| `apk/` | APK de Android (Cordova) con el mismo dashboard; `apk/compilar.ps1` la compila e instala. |
| `run_sync.bat` | Ejecución completa sin interacción ni ventana. No está programado. |
| `Actualizar dashboard.bat` | Ejecución completa con doble clic. |
| `dashboard_al_dia.py` | Trae el código, sincroniza, regenera, comprueba y abre el dashboard en un comando (sin compilar las apps). |
| `AGENTS.md`, `CLAUDE.md` | Instrucciones de los agentes: contrato común (Codex y Claude Code) y memoria técnica de Claude. |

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
- Los datos del reloj (`connectiq/resources/jsonData/`), la app del reloj compilada (`connectiq/bin/`, `*.prg`) y la clave de desarrollador (`*.der`, `*.pem`), que se guarda fuera del repositorio.

Mantén el repositorio privado. Si lo compartes, revisa antes que no se cuele nada de lo anterior.

## Limitaciones

- El plan de entrenamiento está en Supabase (tabla `garmin.plan`). Pon en `.env` la línea `SUPABASE_DB_URL=…` (cadena de conexión del proyecto; nunca en `.env.example`). Se consulta y cambia con `python plan_bd.py ver|poner|borrar`; antes de escribir se valida y, si hay un error, no se guarda nada. Cada valor anterior queda en `garmin.plan_historial`. Sin conexión no se puede consultar el plan ni generar el dashboard. Opcional: guarda el certificado de Supabase en `certs/supabase-ca.crt` para que se verifique el servidor. La semana tipo (qué toca cada día) sigue en el código.
- Todos los datos son de un usuario (`garmin.users`), con sus roles en `garmin.users_roles`. Todavía no hay inicio de sesión: con un solo usuario no hay que configurar nada; con varios, pon `GARMIN_USUARIO=nombre` en `.env`. En una instalación nueva, tras ejecutar `db/esquema_supabase.sql`, crea tu usuario con las dos órdenes que explica al principio. `python datos_bd.py usuario` dice de quién son los datos.
- Los scripts de entrenamientos están en [scripts/entrenamientos/](scripts/entrenamientos/README.md) como referencia para crear sesiones nuevas. No tocan Garmin salvo que se ejecuten con `--ejecutar`.
- Las rutas y el entorno están pensados para Windows.
