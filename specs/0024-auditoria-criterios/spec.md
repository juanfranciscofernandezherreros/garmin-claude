# 0024 — Auditoría criterio por criterio y documentación siempre alineada con las specs (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** auditoría, documentación y proceso
- **Afecta a:**
  - `docs/` (generador y fuentes nuevos, HTML regenerado);
  - `specs/0024-auditoria-criterios/criterios.md` (nuevo: el veredicto de cada criterio);
  - `comprobar.py` (modo `docs`);
  - skills `cambio-sdd` y `documentar-cambios`;
  - `.claude/rules/sdd.md` y `.claude/rules/python.md`;
  - lo que haya que corregir según el resultado;
  - `ARQUITECTURA.md`, `README.md` y `CHANGELOG.md`.
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

1. **La auditoría de la spec 0022 hace una prueba por spec.** Eso no asegura que **cada criterio** se siga cumpliendo hoy. Hay 174 criterios en las 23 specs, y muchos se han tocado después. Por ejemplo:
   - la 0020 amplió las vistas que comprueba el navegador;
   - la 0021 cambió la lista de ficheros de `python.md`;
   - la 0019 movió textos que la 0013 había dejado en el código.

   El usuario quiere que se cumplan todas las specs y que se le diga lo que no tenga interés.
2. **El HTML de ingeniería inversa no se actualiza solo.**
   - Su generador vive fuera del repositorio, en el scratchpad de una sesión.
   - `comprobar.py docs` avisa de lo que falta, pero no garantiza que el historial, la auditoría o el mapa de ficheros reflejen el último cambio.

   El usuario quiere que **specs e ingeniería inversa estén siempre alineadas, en cada cambio**.

## Objetivo

- Cada uno de los 174 criterios tiene un veredicto comprobado contra el código actual, con su prueba. Lo que no cumpla queda arreglado o en el backlog con su motivo.
- El HTML de ingeniería inversa se genera desde el repositorio con un comando, y **ninguna spec se puede cerrar** si el HTML no está regenerado y alineado con ella.

## Alcance

**Incluye:**

1. **Veredicto de cada criterio** en `specs/0024-auditoria-criterios/criterios.md`. Es una tabla con columnas `Spec | CA | Criterio (resumido) | Veredicto | Prueba`. Veredictos:

   | Veredicto | Cuándo |
   |---|---|
   | **Cumple** | Se comprueba hoy y se cumple tal como está escrito. |
   | **Cumple, ampliado por NNNN** | Se cumple, pero una spec posterior lo cambió o lo amplió a propósito. Se nombra la spec. |
   | **Histórico** | El criterio compara «antes y después» de un cambio (huellas iguales), o es del proceso de esa spec (CA-cierre). Se verificó al cerrarla y no se puede repetir sin volver al código de entonces. Se comprueba que la verificación consta en `CHANGELOG.md` y, para CA-cierre, que `comprobar.py specs` pasa. |
   | **No cumple → corregido** | Fallaba y se arregla en esta spec, con su verificación. |
   | **No cumple → backlog** | Fallaba y arreglarlo necesita una decisión o un cambio grande: queda en el backlog con el motivo. |

2. **Pruebas automáticas donde se pueda:**
   - los siete modos de `comprobar.py`;
   - búsquedas en el código;
   - los scripts de escritura sin `--ejecutar`;
   - cruces con `plan.json`.

   El resto, por lectura del código, citando fichero y función.

3. **«Qué sobra o no tiene interés»:** lista razonada, con una recomendación para cada punto (quitar, mantener o decidir), para que el usuario elija. Por ejemplo:
   - `run_sync.bat`, que ya no se programa;
   - las carpetas de `data/` que se descargan y no se usan;
   - la configuración `apk-www` de `.claude/launch.json`, que apunta a una carpeta que no existe;
   - la spec 0003, sustituida;
   - los IDs `OBSOLETO` de los scripts de entrenamientos.

   **No se borra nada** en esta spec.

4. **Documentación siempre alineada** (petición del usuario durante la preparación de la spec):
   - **`docs/generar.py`, en git:** construye `docs/ingenieria-inversa.html` desde el repositorio.
     - Partes generadas: mapa de ficheros (`git ls-files`), historial y auditoría (de `specs/`), veredictos de criterios (de `criterios.md`), modos, pestañas, skills, reglas y secciones de `plan.json`.
     - Partes escritas a mano: el texto y los diagramas, en `docs/fuente/`.
     - Uso: `python docs/generar.py`.
     - Un fichero nuevo sin descripción hace fallar el generador con un mensaje que dice dónde añadirla.
   - **`comprobar.py docs`:** además de lo que ya comprueba (spec 0023), genera el HTML en memoria y lo compara con `docs/ingenieria-inversa.html`. Si no coinciden, error: «el HTML no está alineado: ejecuta `python docs/generar.py`».
   - **Al cerrar una spec:** `comprobar.py specs` ya lanza `docs`, así que una spec no puede cerrarse sin el HTML alineado.
   - El skill `cambio-sdd` ejecuta `docs/generar.py` en el paso de cierre, antes de `comprobar.py specs`.
   - La regla `sdd.md` y el skill `documentar-cambios` lo dicen.
   - La auditoría y el historial **incluyen la spec que se está cerrando**, marcada «en este commit».
   - **La spec que se cierra debe tener su fila de criterios:** `criterios.md` pasa a ser un registro vivo que se completa en cada cierre. `comprobar.py docs` exige una fila por criterio de cada spec cerrada.

5. **HTML:**
   - la sección 14 añade, por cada spec, un desplegable con sus criterios y veredictos, y un recuento total;
   - sección nueva «Qué sobra o no tiene interés»;
   - la sección 11 explica cómo se mantiene alineado.

6. `python.md` (`docs/generar.py` entra en las reglas de Python), `ARQUITECTURA.md`, `README.md` y `CHANGELOG.md`.

**No incluye:**
- **Volver a ejecutar las comparaciones «antes y después»** con el código de entonces. Quedan como «Histórico» con su registro. Si alguna resulta dudosa al revisarla, se vuelve a la spec.
- **Borrar o quitar nada** de lo que salga en «Qué sobra».
- **Ganchos (hooks) de Claude Code o de git.** La alineación se garantiza en el cierre de cada spec, que es donde el proceso ya se para a comprobar. Un gancho en cada edición sería más lento y fallaría con cambios a medias.

## Criterios de aceptación

- [x] CA1 — `criterios.md` tiene una fila por cada criterio de las specs 0001–0023 (174, contados con un script frente a los `spec.md`) y, al cerrar, también los de la 0024. Cada fila tiene veredicto y prueba.
- [x] CA2 — Ningún criterio queda «No cumple» sin estar corregido o en el backlog con motivo.
- [x] CA3 — Cada corrección hecha en esta spec tiene su verificación, y el dashboard sigue pasando `comprobar.py navegador`.
- [x] CA4 — `python docs/generar.py` regenera el HTML desde el repositorio. Ejecutarlo dos veces seguidas da el mismo fichero, byte a byte.
- [x] CA5 — `comprobar.py docs` falla con un mensaje que dice qué ejecutar en estos casos (probado):
  - si el HTML no está regenerado tras un cambio (por ejemplo, una spec nueva cerrada o un fichero nuevo en git);
  - si a una spec cerrada le falta un criterio en `criterios.md`.
- [x] CA6 — El skill `cambio-sdd`, la regla `sdd.md` y el skill `documentar-cambios` incluyen el paso de regenerar el HTML.
- [x] CA7 — El HTML muestra los veredictos spec por spec, el recuento por tipo, la sección «Qué sobra o no tiene interés» con una recomendación por punto, y cómo se mantiene alineado.
- [x] CA8 — El HTML abre sin errores en escritorio, móvil y tema oscuro, y no tiene datos personales.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```
docs/
  generar.py              → escribe ingenieria-inversa.html (determinista)
  fuente/cuerpo.html      texto escrito a mano, con marcadores {{MAPA}}, {{AUDITORIA}}, {{CRITERIOS}}…
  fuente/diagramas.svg    los cinco diagramas
  fuente/ficheros.json    descripción de cada fichero del repositorio (un fichero nuevo se añade aquí)
  ingenieria-inversa.html resultado (en git, para abrirlo con doble clic)
```

- **`generar.py` es determinista:** no escribe la hora, y ordena todo lo que lee.
- La fecha del documento es la del último cambio de `specs/`.
- Se ejecuta con el Python del proyecto y sin dependencias.
- **La auditoría por spec** (spec 0022) pasa del scratchpad a `generar.py`.
- **`comprobar.py docs`** importa `generar.construir()` y compara su resultado con el fichero.

## Riesgos y datos sensibles

- **Tamaño:** 174 criterios. Para que no se quede a medias, `criterios.md` se escribe spec por spec y `comprobar.py docs` exige que esté completo.
- **Una corrección puede romper otra cosa:** después de cada corrección se ejecutan todos los modos de `comprobar.py` y la generación.
- **Cerrar specs cuesta un paso más:** regenerar el HTML. Es un solo comando y el skill lo hace solo.
- **Datos personales:** las pruebas citan funciones, ficheros y claves, nunca valores de `data/`. `generar.py` no lee `data/` ni `dashboard.html`.

## Verificación

- CA1: script que cuenta los criterios en los `spec.md` y las filas de `criterios.md`.
- CA2 y CA3: revisión de la tabla y de las correcciones; `comprobar.py` completo.
- CA4: generar dos veces y comparar con `cmp`.
- CA5: provocar el desajuste en una copia de trabajo (fichero nuevo sin regenerar, fila de criterio borrada) y restaurarlo.
- CA6: lectura.
- CA7 y CA8: navegador del panel.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador). Durante su preparación, el usuario pidió que specs e ingeniería inversa estén siempre alineadas en cada cambio: se añade el punto 4 del alcance y los criterios CA4–CA6.
