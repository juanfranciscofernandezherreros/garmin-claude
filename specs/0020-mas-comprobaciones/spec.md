# 0020 — Más comprobaciones automáticas: gráficas y tema oscuro, reglas y scripts de entrenamientos (SDD)

- **Estado:** cerrada (aprobada de antemano por el usuario junto con todo el backlog pendiente, 24/11)
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad (herramientas de comprobación)
- **Resuelve:**
  - 0016/B1: tema oscuro y gráficas en la comprobación en navegador;
  - 0011/B1: `comprobar.py reglas`;
  - 0012/B1: llevar el arnés de los scripts de entrenamientos al repositorio.
- **Afecta a:** `comprobar_navegador.js`, `comprobar.py` (modos `reglas` y `entrenamientos`), `scripts/entrenamientos/arnes.py` (nuevo), `scripts/entrenamientos/huellas.json` (nuevo), `scripts/entrenamientos/README.md`, skills `cambio-sdd`, `crear-entrenamiento-garmin` y `verificar-dashboard`, `ARQUITECTURA.md`, `README.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Tres comprobaciones que hoy se hacen a mano o no se hacen:
1. **Navegador:** no revisa el tema oscuro ni que cada gráfica se dibuje (un contenedor de gráfica vacío pasa como «pestaña con contenido»).
2. **Reglas:** las reglas `python.md` y `lanzadores.md` listan los ficheros por nombre (spec 0011). Un `.py` o `.bat` nuevo sin añadir se queda sin su regla, y nadie avisa.
3. **Scripts de entrenamientos:** la comparación con un Garmin falso de la spec 0012 vive en el scratchpad. Si cambia `garmin_comun.py`, no hay forma rápida de saber si los scripts siguen enviando lo mismo.

## Objetivo

Las tres cosas se comprueban con un comando, y las dos primeras se ejecutan solas en el momento en que tienen sentido.

## Alcance

**Incluye:**
1. **`comprobar_navegador.js`:**
   - en cada pestaña, error si un contenedor con `id` dentro de una tarjeta está vacío (gráfica sin dibujar);
   - tercera pasada en **escritorio con tema oscuro** (`data-theme="dark"`): mismas comprobaciones, y además el fondo de la página debe ser oscuro y el texto claro.
2. **`comprobar.py reglas`:**
   - lee `paths:` de cada regla de `.claude/rules/`;
   - error si un `.py` o `.bat` del proyecto (fuera de `.venv` y `.git`) no está cubierto por `python.md` o `lanzadores.md`;
   - error si un patrón de una regla coincide con algún fichero de `.venv`;
   - aviso si un patrón no coincide con nada.
   - Se ejecuta en `comprobar.py specs`, que el skill `cambio-sdd` ya lanza al cerrar una spec.
3. **`comprobar.py entrenamientos`:**
   - ejecuta cada `scripts/entrenamientos/create_*.py` con `--ejecutar` dentro de `arnes.py` (Garmin falso y red bloqueada);
   - compara la huella de las llamadas con `scripts/entrenamientos/huellas.json`;
   - `comprobar.py entrenamientos actualizar` reescribe las huellas cuando el cambio es intencionado;
   - un script sin huella da aviso.
   - Lo menciona el skill `crear-entrenamiento-garmin` y el README de la carpeta.
- `ARQUITECTURA.md`, `README.md` y `CHANGELOG.md`.

**No incluye:**
- Capturas ni comparación visual del tema oscuro.
- Ejecutar nada contra Garmin.

## Criterios de aceptación

- [x] CA1 — `comprobar.py navegador` pasa con el dashboard real en tres pasadas (escritorio, móvil y escritorio oscuro), y falla con su mensaje con: una gráfica que no se dibuja y el tema oscuro roto (fondo claro). Probado con copias.
- [x] CA2 — `comprobar.py reglas` pasa con el proyecto, y falla con: un `.py` nuevo en la raíz sin añadir a `python.md` y un patrón que coincide con `.venv`. Probado con ficheros temporales que se borran.
- [x] CA3 — `comprobar.py entrenamientos` da las mismas huellas que se midieron en la spec 0012, con la red bloqueada (comprobado que el arnés corta una conexión real). Falla si un script cambia lo que envía (probado con una copia temporal).
- [x] CA4 — Ningún script se ejecuta contra Garmin: el arnés sustituye `garminconnect.Garmin` antes de importar el script y bloquea los sockets.
- [x] CA5 — `comprobar.py specs` incluye `reglas`. Skills, `ARQUITECTURA.md` y `README.md` lo explican.
- [x] CA6 — `0016/B1`, `0011/B1` y `0012/B1` quedan `hecho (spec 0020, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **Contenedor vacío:** `el.querySelectorAll('.card [id]')` con `innerHTML.trim()===''`. Los mensajes de «sin datos» de las gráficas (`.empty`) cuentan como contenido.
- **Tema oscuro:** se pone `data-theme="dark"` en `<html>` tras cargar. Se mide la luminancia del fondo de `body` (< 0,3) y del color del texto (> 0,6).
- **Reglas:** `PurePosixPath.full_match()` de Python 3.14, que entiende `**`. La lista de ficheros se recorre con `rglob`, saltando `.venv`, `.git` y `node_modules`.
- **Arnés:**
  - `arnes.py` es el del scratchpad de la spec 0012: bloquea `socket` y sustituye `garminconnect.Garmin` por un falso que anota las llamadas;
  - imprime solo la huella SHA-256 (16 caracteres) del JSON de llamadas y el número de llamadas;
  - `huellas.json` guarda `{script: huella}`. No contiene datos personales: son huellas de entrenamientos ya versionados.

## Riesgos y datos sensibles

- **Escribir en Garmin por error:** ver CA4. Además, si el falso no se aplicara, la red bloqueada impide la conexión.
- **Falsos positivos de contenedor vacío** (un `id` que se rellena más tarde o que es solo un ancla): se revisa con el dashboard real y, si hace falta, se excluye por nombre con un comentario.
- **Ficheros temporales de las pruebas de `reglas`:** se crean y se borran en la misma prueba; se comprueba con `git status` que no queda nada.

## Verificación

- CA1: copias rotas de `dashboard.html` en el scratchpad.
- CA2: ficheros temporales en la raíz y una copia de la regla en el scratchpad.
- CA3: comparar con las huellas de la spec 0012 (en su CHANGELOG no constan; sí en el scratchpad de esta sesión) y una copia temporal de un script con un ritmo cambiado.
- CA5: lectura.

## Registro de cambios de la spec

- 2026-11-24 — creada y aprobada (aprobación previa del usuario para todo el backlog pendiente).
- 2026-11-24 — implementada y cerrada. CA1–CA6 y CA-cierre verificados. Cambios frente al diseño: los contenedores vacíos se buscan solo entre `div` (los SVG tienen elementos con id vacíos a propósito), y las pruebas de `reglas` se hicieron en una copia del proyecto en el scratchpad en lugar de con ficheros temporales en la raíz.
