# 0036 — Histórico de cambios de git en la ingeniería inversa (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** documentación
- **Afecta a:** `docs/generar.py`, `docs/fuente/cuerpo.html`, `docs/ingenieria-inversa.html`, `comprobar.py` (modo `docs`)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

`docs/ingenieria-inversa.html` cuenta qué hace cada spec («Historial»), pero no qué se ha subido a git, cuándo y en qué commit. Para ver la historia real hay que ir a la terminal.

## Objetivo

Un apartado nuevo, «Histórico de cambios en git», generado desde el propio repositorio, que enseñe cada commit y lo cruce con las specs.

## Alcance

**Incluye:**
- **Apartado nuevo en el documento** (y en su índice), después de «Historial»:
  - **Resumen:** número de commits, primer y último commit, commits que citan una spec, commits «sin spec» y commits de otro tipo.
  - **Tabla de commits**, del más reciente al más antiguo: hash corto, fecha, título del mensaje, spec o specs que cita (enlazadas a su fila del historial) y tamaño del cambio (ficheros, líneas añadidas y quitadas).
  - **Cruce con las specs:** specs cerradas sin ningún commit que las cite, y commits por spec.
- **Solo datos del repositorio:** hash, fecha y título de cada commit, y números de `git log --shortstat`. Ni autor, ni correo, ni contenido de ficheros (privacidad).
- **Determinista** (la regla de la spec 0024 sigue valiendo): el documento lista los commits hasta el anterior a aquel en que se guardó el propio HTML. Al generar antes de hacer commit, son los de `HEAD`; después del commit, `comprobar.py docs` vuelve a llegar al mismo resultado (el HTML no puede contener el hash del commit que lo guarda). Así `comprobar.py docs` no falla en cada commit.

- **Corrección de la auditoría (ampliación aprobada en el chat):** la prueba de código de cada spec busca también en `ui/*.js` (en la spec 0034 el código salió de `build_dashboard.py` a `ui/`), y el control de commit reconoce «specs NNNN y NNNN». Con esto, las 9 specs que salían en rojo por falsas alarmas (0009, 0013, 0014, 0015, 0019, 0025, 0026, 0032, 0033) se evalúan bien. La sección de git usa la misma regla para leer las specs de cada commit.

**No incluye:**
- Rellenar los «Commit: pendiente» del `CHANGELOG.md` con su hash (backlog B1).
- Una comprobación que falle si una spec cerrada no tiene commit (backlog B2; este apartado solo lo enseña).

## Criterios de aceptación

- [x] CA1 — El documento tiene el apartado «Histórico de cambios en git» en el índice, con resumen, tabla y cruce con las specs.
- [x] CA2 — La tabla tiene todos los commits del repositorio (salvo el que guarda el propio HTML), con hash, fecha, título, specs y tamaño, y ningún dato de autor.
- [x] CA3 — Generar, hacer commit y volver a ejecutar `comprobar.py docs` da OK sin regenerar (determinista).
- [x] CA4 — `comprobar.py specs`, `reglas` y `docs` OK, y el documento se ve bien en el navegador (escritorio y móvil, claro y oscuro).
- [x] CA5 — La auditoría no da falsas alarmas: ninguna spec falla un control por buscar el código solo en `build_dashboard.py` o por escribir «specs NNNN y NNNN».
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». (Fijo en todas las specs.)

## Diseño

- `docs/generar.py`: función que lee `git log --format=… --shortstat` hasta el commit de referencia (el padre del último commit que tocó `docs/ingenieria-inversa.html`, o `HEAD` si el HTML tiene cambios sin subir) y pinta el apartado con el mismo estilo del resto del documento. Las specs se reconocen en el título por `spec NNNN` / `specs NNNN y NNNN` y «sin spec».
- `docs/fuente/cuerpo.html`: sección nueva con su marcador (`{{GIT}}`) y entrada en el índice.

## Riesgos y datos sensibles

- Los títulos de commit no llevan datos personales (regla `privacidad.md`); igualmente no se incluyen autor ni correo.
- Si la referencia del commit falla (repositorio sin historial), el apartado lo dice en vez de romper la generación.

## Verificación

- CA1, CA2: abrir el documento y contar filas frente a `git log --oneline`.
- CA3: generar, commit, `comprobar.py docs`.
- CA4: comprobaciones y navegador con `verificar-dashboard` aplicado al documento.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — aprobada. Ampliada con la corrección de la auditoría (CA5), aprobada en el chat antes de hacerla.
- 2026-11-25 — Diseño final de la referencia: el generador (`docs/generar.py`) escribe con `HEAD`; `comprobar.py docs` usa `ref_historico()` (HEAD si el HTML tiene cambios sin subir; si no, el anterior al último commit que lo tocó). Probado en una copia del repositorio: OK antes del commit, después y tras otro commit sin regenerar. La auditoría pasa de 26/35 a 35/35 specs. Cerrada.
