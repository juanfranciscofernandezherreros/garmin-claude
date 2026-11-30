# 0060 — Composición corporal de la báscula (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad
- **Afecta a:** `db/esquema_supabase.sql`, `datos_bd.py`, `datos_dashboard.py`, `build_dashboard.py` (pestaña nueva «Peso»), `android/paridad.json`, `comprobar.py`, documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La báscula Xiaomi da mucho más que el peso (grasa, agua, músculo, grasa visceral…), pero el proyecto solo guarda kilos. El usuario quiere verlo en el dashboard y revisarlo **cada lunes**.

## Objetivo

Una pestaña **Peso** con la última medición de la báscula, la diferencia con la anterior y el historial, para revisar la evolución semana a semana.

## Alcance

**Incluye:**
- Tabla nueva `garmin.bascula` (una fila por usuario y fecha): peso, puntuación corporal, grasa corporal (%), grasa a perder (kg), agua (%), grasa visceral, masa ósea (kg), músculo (kg), proteína (%), metabolismo basal (kcal) y edad corporal. RLS activado, sin políticas, filtrado por `usuario_actual()`.
- `datos_bd.py`: `bascula AAAA-MM-DD campo=valor …` (apunta o corrige), `basculas` (lista) y `quitar-bascula AAAA-MM-DD`. El peso de la báscula se apunta también como pesaje a mano en `garmin.pesos`, para que Nutrición y Forma lo usen.
- `leer_todo()` y `datos_dashboard.py` llevan las mediciones a `PL.bascula`.
- Pestaña **Peso** (`data-t="ps"`): tarjeta «Última medición» (cada valor con su flecha y diferencia con la anterior, en color según si mejora o empeora), tarjeta «Evolución» (gráfica de peso, grasa y músculo) y tabla «Historial» (una fila por lunes/medición). Sin datos: aviso de cómo apuntarlos.
- Rutina de los lunes: el usuario dicta los valores en el chat, Claude los apunta con `datos_bd.py bascula` y regenera el dashboard (sin spec, como un cambio de plan dictado).
- Apunte de la primera medición (la de hoy, 30/11) al terminar.

**No incluye:**
- Leer la báscula Xiaomi automáticamente (Zepp Life / Mi Fit no tiene API oficial): backlog B1.
- Pantalla en la app nativa (Kotlin): las tarjetas quedan `pendiente` en `android/paridad.json` (aviso, no error): backlog B2.
- Nada programado: el lunes se hace a mano cuando el usuario lo pide.

## Criterios de aceptación

- [x] CA1 — `garmin.bascula` existe en Supabase con RLS, sin políticas ni permisos para `anon`/`authenticated`, y en `db/esquema_supabase.sql`.
- [x] CA2 — `datos_bd.py bascula` guarda/corrige una medición (rechaza campos desconocidos, valores fuera de rango y fechas futuras), `basculas` las lista y `quitar-bascula` borra una; el peso queda también como pesaje a mano.
- [x] CA3 — La pestaña Peso muestra la última medición con diferencias respecto a la anterior, la gráfica y el historial; sin datos, un aviso.
- [x] CA4 — Consola sin errores; a 375 px, sin scroll horizontal; tema claro y oscuro.
- [x] CA5 — `comprobar.py` pasa (las tarjetas nuevas, `pendiente` en `paridad.json`).
- [x] CA6 — `ARQUITECTURA.md`, `docs/fuente/`, `docs/criterios.md`, `CHANGELOG.md` y README al día; `python docs/generar.py` regenerado.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Tabla con columnas numéricas con nombre (no JSONB) para validar rangos y ordenar por fecha.
- Nombres de campo del CLI: `peso`, `puntuacion`, `grasa`, `grasa_perder`, `agua`, `visceral`, `osea`, `musculo`, `proteina`, `basal`, `edad`. Coma o punto decimal.
- Pestaña nueva en vez de ampliar Nutrición: el usuario pidió «un apartado que signifique peso», y Nutrición ya es larga. `renderPs()` en `build_dashboard.py`; cálculos (diferencias, sentido de mejora) en `ui/peso.js`, como `ui/nutricion.js`.
- Sentido de mejora: bajan bien peso, grasa, grasa a perder, visceral y edad corporal; suben bien puntuación, agua, músculo, proteína y masa ósea; basal, neutro.

## Riesgos y datos sensibles

- Datos de salud: solo en Supabase y en el HTML local (fuera de git). Spec, commits y changelog sin valores concretos.
- Índices posicionales de pestañas: la nueva se añade al final del menú para no mover las demás.

## Verificación

- CA1: `list_tables`/consulta de permisos en Supabase.
- CA2: ejecutar los tres comandos con un valor inválido y uno válido.
- CA3–CA4: navegador del panel, escritorio y 375 px, ambos temas.
- CA5–CA6: `python comprobar.py` y `python docs/generar.py`.

## Registro de cambios de la spec

- 2026-11-30 — creada y aprobada por el usuario.
- 2026-11-30 — grasa visceral sin decimales (la báscula la da entera); la próxima revisión es el lunes siguiente a la última medición. Cerrada.
