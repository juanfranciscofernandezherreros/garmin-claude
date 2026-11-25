# garmin-claude

Panel personal de entrenamiento construido con datos de Garmin Connect. Descarga tus actividades y tu recuperación, y genera un único `dashboard.html` que funciona sin internet.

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

- **Doble clic en `Actualizar dashboard.bat`:** levanta la base de datos PostgreSQL en Docker, sincroniza, descarga los detalles nuevos, los carga en la base de datos, regenera el dashboard y lo abre. Si Docker Desktop no está arrancado, avisa y sigue sin base de datos.
- **Base de datos:** `docker compose up -d --wait` la levanta a mano y `docker compose exec bd psql -U garmin garmin` abre una consola SQL. Solo escucha en `127.0.0.1`; la contraseña está en `.env`, que se crea solo la primera vez y no se sube a git.
- **Solo generar, sin Garmin:** `python build_dashboard.py` regenera el dashboard con los datos que ya tienes. Al terminar lo comprueba solo y avisa si el HTML ha quedado roto.
- **Comprobar a mano:** `python comprobar.py plan` revisa el formato de `plan.json`, `python comprobar.py dashboard` revisa el HTML, `python comprobar.py navegador` abre el dashboard en Edge o Chrome sin ventana y pulsa cada pestaña en escritorio, en móvil y en tema oscuro, `python comprobar.py specs` revisa que las specs cerradas estén completas (y las reglas), `python comprobar.py entrenamientos` prueba los scripts de entrenamientos con un Garmin falso, sin tocar tu cuenta, y `python comprobar.py docs` revisa que `docs/ingenieria-inversa.html` siga al día. La generación ya ejecuta `dashboard` y `navegador` al terminar. Necesita Node instalado para la parte de JavaScript y para la del navegador; si falta, avisa y sigue.
- **`run_sync.bat`:** el mismo proceso, sin ventana ni apertura del navegador. Sirve si algún día quieres programarlo en el Programador de tareas de Windows.
- **Vista local sin caché:** `python serve.py 8765 .` y abre `http://127.0.0.1:8765/dashboard.html`.

## Estructura

| Fichero | Función |
|---|---|
| `garmin_login.py` | Inicio de sesión una vez; guarda solo los tokens. |
| `garmin_sync.py` | Descarga datos diarios, actividades, perfil, báscula, umbral y rendimiento. |
| `garmin_details.py` | Descarga el detalle de cada actividad nueva. |
| `backfill_stats.py` | Rellena histórico de estadísticas, sueño o VFC desde una fecha. |
| `plan.json` | El plan de entrenamiento: carreras, semanas, sesiones de calidad y sesiones concretas por fecha. |
| `build_dashboard.py` | Genera `dashboard.html` a partir de los datos y de `plan.json`. |
| `coach.py` | Motor del Resumen. |
| `ui/mobile.css`, `ui/mobile.js` | Estilos y comportamiento móvil; se incrustan en el HTML. |
| `serve.py` | Servidor local sin caché. |
| `comprobar.py` | Comprobación automática del formato de `plan.json`, del dashboard (también en un navegador sin ventana) y de las specs. |
| `comprobar_navegador.js` | Lo usa `comprobar.py navegador` para pulsar cada pestaña en Edge o Chrome sin ventana. |
| `scripts/entrenamientos/` | Scripts de referencia para crear entrenamientos en Garmin y enviarlos al reloj. |
| `docker-compose.yml`, `.env.example` | Base de datos PostgreSQL en Docker y plantilla de credenciales. |
| `db/esquema.sql` | Tablas de la base de datos. |
| `cargar_bd.py` | Carga `data/` en la base de datos sin duplicar. |
| `run_sync.bat` | Ejecución completa sin interacción ni ventana. No está programado. |
| `Actualizar dashboard.bat` | Ejecución completa con doble clic. |

La documentación completa está en [ARQUITECTURA.md](ARQUITECTURA.md). Para una visión visual del proyecto (diagramas, mapa de ficheros, flujo de datos y auditoría del proceso SDD), abre con doble clic [docs/ingenieria-inversa.html](docs/ingenieria-inversa.html): un único HTML sin internet. Se regenera con `python docs/generar.py`.

## Privacidad

Este proyecto maneja datos de salud y entrenamiento. Por eso el repositorio no incluye:

- `data/`: tus actividades y mediciones.
- `.garmin_tokens`: credenciales de sesión de Garmin.
- `dashboard.html`: contiene todos tus datos incrustados.
- Los logs (`sync.log`, `sync_output.log`).

Mantén el repositorio privado. Si lo compartes, revisa antes que no se cuele nada de lo anterior.

## Limitaciones

- El plan de entrenamiento está en `plan.json`. Edítalo y regenera; antes de generar se valida su formato (fechas, tipos de día, km, semanas) y, si hay un error, la generación se para y dice en qué sección, en qué entrada y qué está mal. La semana tipo (qué toca cada día) sigue en el código.
- Los scripts de entrenamientos están en [scripts/entrenamientos/](scripts/entrenamientos/README.md) como referencia para crear sesiones nuevas. No tocan Garmin salvo que se ejecuten con `--ejecutar`.
- Las rutas y el entorno están pensados para Windows.
