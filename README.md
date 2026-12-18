# garmin-claude 
 
Panel personal de entrenamiento construido con datos de Garmin Connect. Descarga tus actividades y tu recuperación, y las enseña en una web local de React conectada a una API de tu ordenador. Los datos y el plan se guardan en un PostgreSQL de tu ordenador; internet solo hace falta para hablar con Garmin.

## Qué incluye

- **Hoy:** la sesión del día, la próxima carrera, la semana en curso, la recuperación y el botón **Recalcular**.
- **Resumen:** un análisis del entrenador con veredicto, avisos, consejos y los números clave.
- **Agenda:** una tarjeta por día con el plan, lo que hiciste, la recuperación y un resumen escrito, con consejo para el día siguiente.
- **Forma:** zapatillas y su desgaste, estado de entrenamiento y equilibrio de carga de Garmin, VO2 máx., predicciones de carrera, umbral de lactato y peso.
- **Actividad:** lista filtrable de actividades, con detalle de vueltas, zonas de FC, series y clima.
- **Plan:** calendario del plan de entrenamiento y cumplimiento semanal.
- **Artículos:** explicaciones del plan para releer, como «Los cuatro entrenamientos clave». Se piden a Claude.
- **Nutrición:** calendario para ver qué comer cada día, calorías y carbohidratos según el tipo de día y menús de ejemplo.
- **Mi agenda de comidas:** en Nutrición, apunta lo que comes cada día, corrígelo y consulta días anteriores (se usa en el ordenador).
- **Notas:** agenda de notas por fecha (se usa en el ordenador).
- **Peso:** lo que marca la báscula (peso, IMC, grasa, agua, músculo, grasa visceral y demás), con la diferencia respecto a la medición anterior, gráficas e historial. Se revisa los lunes.
- **Entrenamientos:** lee el PDF del mes y crea en Garmin la sesión que elijas, solo si confirmas.
- **Seguimiento:** cómo ha ido cada día (dolor, fatiga, sueño, comentarios y fuerza). Los km, minutos y pulso salen ya rellenados con lo de Garmin. Incluye semáforo, plan frente a realidad, simulador de ritmos y exportar a CSV.

Funciona en escritorio y en móvil, con tema claro u oscuro. La fuerza sale como una sesión aparte de la de correr el mismo día.

## Cómo arrancarlo y tenerlo al día

**Para abrir el dashboard: doble clic en `Abrir dashboard.bat`.** Para traer lo último de Garmin, aparte: doble clic en `Actualizar dashboard.bat`, o `.\.venv\Scripts\python.exe backend\app\cli\dashboard_al_dia.py`. Necesitas internet para Garmin y el PostgreSQL local encendido. No hace falta Docker.

`Actualizar dashboard.bat` hace solo esto, en orden:

1. Descarga de Garmin lo que falte desde la última vez y lo guarda en la base local.
2. Descarga el detalle de las actividades nuevas.

No genera ningún HTML ni compila nada. `Abrir dashboard.bat` cierra antes el dashboard que hubiera abierto, compila la web si ha cambiado y lo abre en el navegador, junto con una ventana negra.

**Mientras esa ventana negra esté abierta, el dashboard está en `http://127.0.0.1:5180` y pide los datos a la API local.** Un cambio del plan, una nota o un pesaje se ven al cambiar de pestaña o recargar; los datos nuevos de Garmin necesitan sincronizar: el botón **«Sincronizar Garmin»**, arriba a la derecha, trae lo último y vuelve a pintar la página (tarda un minuto, más o menos). Al pie hay un enlace «Volver a leer» para forzar la lectura sin sincronizar. Cuando termines, cierra la ventana.

### Qué usar en cada caso

| Quiero… | Haz esto |
|---|---|
| Ver mis datos de hoy (por ejemplo, después de entrenar) | Primero sincroniza el reloj con Garmin Connect. Después, con el dashboard abierto, pulsa «Sincronizar Garmin», arriba a la derecha (o doble clic en `Actualizar dashboard.bat`). |
| Ajustar el plan a lo que has hecho | En **Hoy**, pulsa **Recalcular** (ver abajo). |
| Solo abrir el dashboard, sin descargar nada | Doble clic en `Abrir dashboard.bat`. |
| Saber si vas bien para tu objetivo de la media | Dile a Claude: «haz la revisión de la media». Sincroniza, te pregunta lo que falte y te da una recomendación. |
| Saber si alguna pestaña dice algo que no cuadra | Dile a Claude: «revisa todas las pestañas». Las lee todas y te dice qué no cuadra, sin cambiar nada. |
| Ver en tu dashboard un cambio que ha hecho Claude | Dile a Claude: «pásalo». Lo sube a main, pone al día tu carpeta y reinicia el dashboard. |
| El dashboard avisa de contradicciones o de que se ha actualizado | El primer aviso dice qué semana o día no cuadra: pídele a Claude que lo corrija. Con el segundo, cierra la ventana y vuelve a abrir `Abrir dashboard.bat`. |
| Apuntar una nota | Ábrelo como arriba y usa la pestaña **Notas**. |
| Cambiar el plan | Díselo a Claude y recarga el dashboard. |
| Ver la documentación de la API local | Con el dashboard abierto, entra en `http://127.0.0.1:5182/api/v1/docs` (Swagger). Las consultas enseñan tus datos reales; desde ahí no se puede escribir. |
| Apuntar la báscula (los lunes) | `.\.venv\Scripts\python.exe backend\app\cli\datos.py bascula AAAA-MM-DD peso=… grasa=… agua=…` (o dictárselo a Claude) y recargar el dashboard. |
| Apuntar un pesaje a mano | `.\.venv\Scripts\python.exe backend\app\cli\datos.py peso AAAA-MM-DD KG` y recargar el dashboard. |

Abre siempre el dashboard con `Abrir dashboard.bat`: la web necesita la API local. Ya no existe ninguna copia sin conexión ni app del móvil o del reloj (spec 0095).

### Primera vez (o en otro ordenador)

Necesitas Windows, Python 3.14 (o compatible), Git, una cuenta de Garmin Connect y PostgreSQL en este ordenador, con el esquema de [backend/db/](backend/db/README.md), y Node 24 o posterior (compila la web; la primera vez descarga sus dependencias y necesita internet). Los comandos se ejecutan dentro de la carpeta del proyecto.

1. Crea el entorno de Python:

   ```powershell
   python -m venv .venv
   ```

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock
   ```

2. Si **no** tienes ya un fichero `.env`, créalo a partir del ejemplo:

   ```powershell
   Copy-Item .env.example .env
   ```

   Ábrelo y pon en `GARMIN_DB_URL` la cadena de tu PostgreSQL local (solo se admite `localhost`, `127.0.0.1` o `::1`). Escríbela solo en `.env`, nunca en `.env.example`.

3. Inicia sesión una vez en Garmin. La contraseña no se guarda, solo la sesión:

   ```powershell
   .\.venv\Scripts\python.exe backend\app\cli\garmin_login.py
   ```

4. Doble clic en `Actualizar dashboard.bat`. Si la base de datos está vacía, la primera vez descarga 90 días. Para traer desde una fecha concreta:

   ```powershell
   .\.venv\Scripts\python.exe backend\app\cli\garmin_sync.py --since 2026-06-01
   ```

La sincronización también recoge lo que cambia (últimos 30 días de actividades; las de los últimos 7 se vuelven a bajar enteras siempre) y los datos diarios que faltaban. Si una actividad ya no está en Garmin, solo avisa. Para borrarla también del dashboard, después de revisar el aviso:

```powershell
.\.venv\Scripts\python.exe backend\app\cli\garmin_sync.py --borrar-eliminadas
```

### Si algo falla

| Mensaje o síntoma | Qué hacer |
|---|---|
| `no se puede conectar con la base local` | Comprueba que PostgreSQL está encendido y la cadena `GARMIN_DB_URL` de `.env`. |
| `falta GARMIN_DB_URL` | Repite el paso 2 de «Primera vez». |
| `No hay tokens` o error al entrar en Garmin | Ejecuta otra vez `backend\app\cli\garmin_login.py`. |
| Falta la actividad de hoy | Sincroniza el reloj con Garmin Connect y vuelve a ejecutar `Actualizar dashboard.bat`. |
| La pestaña Notas dice que no puede guardar | Abre el dashboard con `Abrir dashboard.bat` y deja su ventana abierta. |
| El dashboard se ve como antes de un cambio del programa | Cierra la ventana negra y vuelve a abrir el dashboard. |
| `El puerto 5180 (o 5182) ya está en uso` | Vuelve a abrir `Abrir dashboard.bat`: cierra el anterior. Si sigue igual, el puerto lo usa otro programa. |
| Git rechaza un commit o un push («Commit rechazado», «Push rechazado») | Es la política de Git (spec 0080): crea la rama del cambio desde `main` o escribe el mensaje como `tipo(NNNN): descripción`, según diga el aviso. Nunca `--no-verify`. |

El detalle de cada fallo queda en `sync.log`.

## Entrenamientos desde un PDF (spec 0098)

La pestaña **Entrenamientos** lee el PDF del mes en tu ordenador, enseña sus sesiones y crea en Garmin Connect la que elijas, solo cuando confirmas. Necesita [Ollama](https://ollama.com) en marcha con el modelo `qwen3.5:4b` (o el que pongas en `GARMIN_OLLAMA_MODELO`), el esquema de `backend/db/schema.sql` aplicado y la sesión de Garmin iniciada (`backend/app/cli/garmin_login.py`). El PDF no se guarda.

## Plan y calendario de Garmin (spec 0100)

En la pestaña **Plan**, el botón naranja **«Sincronizar»** trae al plan lo que hay en tu calendario de Garmin: crea lo que falta, actualiza lo que ha cambiado y borra lo futuro que ya no está allí. Lo de hoy y lo pasado no se borra. No escribe nada en Garmin.

## Recalcular (en Hoy)

El botón **Recalcular** sincroniza, mira los kilómetros de la semana pasada y cómo estás según **Seguimiento**, y propone esta semana y la siguiente. No cambia nada hasta que pulses **«Aceptar y actualizar Garmin»**.

- Con el 90 % o más de la semana y en verde, se sigue el plan.
- Con menos, recorta rodajes y tiradas, nunca a menos de la mitad.
- En amarillo recorta un 25 % más y cambia la calidad por rodaje suave. En rojo no recalcula.
- No toca carreras, días pasados ni desde dos semanas antes de la media.

**Fallo conocido:** si Garmin falla al aceptar, el plan queda cambiado y volver a pulsar no reintenta la subida. Revisa el aviso de fallos y el calendario del reloj.

## Cómo está repartido (specs 0089 y 0091)

Todo el programa está en `backend/` (API local, cálculos, base, Garmin y órdenes en `backend/app/cli/`) y la página en `frontend/`, que solo pinta lo que le da la API. `Abrir dashboard.bat` arranca los dos: la API en `127.0.0.1:5182` y la página en `127.0.0.1:5180`. Ninguno de los dos escucha fuera de tu ordenador. Instalar o actualizar sus dependencias: `.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock`.

## Otras tareas

- **Báscula (spec 0060):** `python backend\app\cli\datos.py bascula AAAA-MM-DD campo=valor …` apunta o corrige una medición (campos: `peso`, `puntuacion`, `grasa`, `grasa_perder`, `agua`, `visceral`, `osea`, `musculo`, `proteina`, `basal`, `edad`); el peso se apunta también como pesaje a mano. `basculas` las lista y `quitar-bascula AAAA-MM-DD` borra una.
- **Pesajes a mano:** `python backend\app\cli\datos.py peso AAAA-MM-DD KG` los apunta (mandan sobre los de Garmin del mismo día); `pesos` los lista y `quitar-peso AAAA-MM-DD` borra uno.
- **Notas:** abre el dashboard con `Abrir dashboard.bat` (deja la ventana abierta) y escribe en la pestaña Notas. No hay que crear ninguna cuenta.
- **Comprobar a mano:** `python comprobar.py plan` revisa el formato del plan, `python comprobar.py retirado` vigila que no vuelva nada de lo retirado en la spec 0095, `python comprobar.py specs` revisa que las specs cerradas estén completas (y las reglas), `python comprobar.py entrenamientos` prueba los scripts de entrenamientos con un Garmin falso, sin tocar tu cuenta, y `python comprobar.py docs` revisa que `docs/ingenieria-inversa.html` siga al día. Necesita Node instalado para la parte de JavaScript; si falta, avisa y sigue.
- **Integración continua (spec 0085):** cada PR contra `main` ejecuta en GitHub el workflow «CI», con el check **CI / calidad obligatoria**: la misma matriz que `python comprobar.py ci` en tu ordenador. Cada comprobación sale `OK`, `ERROR` u `OMITIDA`, y el check solo pasa si todas las obligatorias están en `OK`; las que necesitan tu base se omiten con su motivo. No usa credenciales ni tus datos. El resumen está en la pestaña «Checks» de la PR. Pasar el check no mezcla nada: el «pásalo» sigue siendo tuyo.
- **`run_sync.bat`:** el mismo proceso, sin ventana ni apertura del navegador. Sirve si algún día quieres programarlo en el Programador de tareas de Windows.
- **Dos agentes (spec 0082 y 0084):** Codex analiza y prepara la spec, el plan y las tareas (`$speckit-specify`, `$speckit-plan`, `$speckit-tasks`, `$speckit-analyze`) y Claude Code los implementa (`/speckit-implement`); tú apruebas la spec, el plan y el «pásalo». Para pasar de uno a otro, se versiona `handoff.md` y se ejecuta `comprobar.py transferencia <handoff.md>` antes de editar. Las instrucciones comunes están en [AGENTS.md](AGENTS.md). Sin Codex, todo sigue funcionando solo con Claude Code, como hasta ahora.

## Estructura

| Fichero | Función |
|---|---|
| `backend/app/cli/` | Órdenes: `garmin_login.py`, `garmin_sync.py`, `garmin_details.py`, `backfill_stats.py`, `datos.py` (datos, pesajes y báscula), `plan.py` (plan), `servidor_local.py` y `dashboard_al_dia.py`. |
| `backend/` | API local, cálculos, base de datos y Garmin (specs 0089 y 0091). |
| `backend/db/` | Esquema y migraciones de la base. |
| `frontend/` | La web (React): pinta lo que calcula el backend; `frontend/montaje.py` la compila y `frontend/serve.py` la sirve. Para trabajar en ella: `npm ci`, `npm run test` y `npm run test:e2e` dentro de `frontend/`. |
| `specs/` | Una carpeta por cambio. En `specs/0000-reconocimiento/` están el [mapa del sistema](specs/0000-reconocimiento/mapa-sistema.md) y la [memoria histórica](specs/0000-reconocimiento/memoria-historica.md). |
| `comprobar.py` | Comprobación automática del formato del plan, de la guarda de lo retirado y de las specs. |
| `scripts/entrenamientos/` | Scripts de referencia para crear entrenamientos en Garmin y enviarlos al reloj. |
| `Abrir dashboard.bat` | Abre el dashboard en el ordenador: arranca la API y la página. |
| `docs/openapi-v1.json`, `backend/app/api/vendor/swagger-ui/` | Descripción OpenAPI de la API local y la copia de Swagger UI que la muestra en `/api/v1/docs`. |
| `.env.example` | Ejemplo de la cadena de conexión local. |
| `run_sync.bat` | Ejecución completa sin interacción ni ventana. No está programado. |
| `Actualizar dashboard.bat` | Ejecución completa con doble clic. |
| `AGENTS.md`, `CLAUDE.md` | Instrucciones de los agentes: contrato común (Codex y Claude Code) y memoria técnica de Claude. |

La documentación completa está en [ARQUITECTURA.md](ARQUITECTURA.md). Para una visión visual del proyecto (diagramas, mapa de ficheros, flujo de datos y auditoría del proceso SDD), abre con doble clic [docs/ingenieria-inversa.html](docs/ingenieria-inversa.html): un único HTML sin internet. Se regenera con `python docs/generar.py`.

## Privacidad

Este proyecto maneja datos de salud y entrenamiento. Por eso el repositorio no incluye:

- `.env`: la cadena de conexión a la base local.
- `data/`: los ficheros de antes de la spec 0041; ya no se usan.
- `.garmin_tokens`: credenciales de sesión de Garmin.
- `*.der`, `*.pem`, `*.keystore`, `*.jks`: claves; se guardan fuera del repositorio.
- Los logs (`sync.log`, `sync_output.log`).

Mantén el repositorio privado. Si lo compartes, revisa antes que no se cuele nada de lo anterior.

## Limitaciones

- El plan de entrenamiento está en la base local (tabla `garmin.plan`). Se consulta y cambia con `python backend\app\cli\plan.py ver|poner|borrar`; antes de escribir se valida y, si hay un error, no se guarda nada. Cada valor anterior queda en `garmin.plan_historial`. Sin la base encendida el dashboard no enseña nada. La semana tipo (qué toca cada día) sigue en el código.
- Todos los datos son de un usuario (`garmin.users`), con sus roles en `garmin.users_roles`. Todavía no hay inicio de sesión: con un solo usuario no hay que configurar nada; con varios, pon `GARMIN_USUARIO=nombre` en `.env`. En una instalación nueva, tras ejecutar `backend/db/schema.sql`, crea tu usuario con las dos órdenes que explica al principio. `python backend\app\cli\datos.py usuario` dice de quién son los datos.
- Los scripts de entrenamientos están en [scripts/entrenamientos/](scripts/entrenamientos/README.md) como referencia para crear sesiones nuevas. No tocan Garmin salvo que se ejecuten con `--ejecutar`.
- Las rutas y el entorno están pensados para Windows.
