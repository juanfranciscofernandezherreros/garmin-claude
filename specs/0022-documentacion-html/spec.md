# 0022 — Ingeniería inversa del proyecto en un HTML (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** documentación
- **Afecta a:** `docs/ingenieria-inversa.html` (nuevo), `ARQUITECTURA.md` (inventario y §12), `README.md`, `CLAUDE.md` (ficheros clave), skill `documentar-cambios`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Toda la documentación técnica está en `ARQUITECTURA.md`: 535 líneas de texto y tablas, sin diagramas. Cuesta ver de un vistazo cómo encajan las piezas:
- qué descarga cada script y dónde lo guarda;
- cómo se genera el dashboard y qué datos llegan al navegador;
- cómo decide el plan qué toca cada día;
- qué comprueba cada comprobación;
- y cómo se trabaja con Claude (skills, reglas y SDD).

## Objetivo

Un único HTML, que se abre con doble clic y sin internet, que explica el proyecto entero de forma visual. Leyéndolo, alguien que no lo conoce entiende qué hace cada pieza, cómo fluyen los datos y dónde tocar para cada cambio.

## Alcance

**Incluye** `docs/ingenieria-inversa.html`, hecho leyendo el código actual (no solo `ARQUITECTURA.md`). Secciones:
1. **Visión general:** qué es, para quién y el ciclo diario en un diagrama.
2. **Mapa de ficheros:** cada fichero del repositorio, qué hace y cuándo se ejecuta.
3. **Flujo de datos:** diagrama Garmin → `data/` → `build_dashboard.py` → `dashboard.html`, con cada carpeta de `data/` y su método de la API.
4. **Generación del dashboard:** pasos de `build_dashboard.py`, bloques incrustados (`D`, `X`, `PL`) y la forma de cada parte de `PL`.
5. **Plan de entrenamiento:** secciones de `plan.json`, semana tipo, tipos de día, cómo `steps()` elige texto y plantilla, y huecos.
6. **Resumen del entrenador** (`coach.py`): qué mide, umbrales y salida.
7. **Interfaz:** pestañas y sus funciones, componentes (`bars`, `line`), Agenda, diseño, colores, decimales y móvil.
8. **Escritura en Garmin:** scripts de entrenamientos y material, `garmin_comun.py`, protección `--ejecutar` y arnés.
9. **Comprobaciones:** los modos de `comprobar.py` y qué detecta cada uno, con un diagrama de cuándo se ejecuta cada uno.
10. **Lanzadores y uso diario:** `.bat` y la rutina manual.
11. **Trabajo con Claude:** skills, reglas y proceso SDD (spec → aprobación → tareas → backlog → changelog), con diagrama.
12. **Puntos frágiles** y **cómo hacer los cambios habituales** (qué fichero tocar para cada cosa).
13. **Historial:** resumen de las specs 0001–0022.
14. **Auditoría del SDD** (pedida por el usuario durante la spec): por cada spec 0001–0021, comprobar contra el repositorio que:
    - tiene sus tres ficheros y estado final;
    - tiene los criterios marcados y las tareas hechas;
    - tiene entrada en `CHANGELOG.md` y commit propio en git;
    - lo que entregó sigue existiendo en el código (una prueba concreta por spec);
    - y `ARQUITECTURA.md` lo refleja.
    
    También que todos los ítems de backlog tienen un estado final coherente. Lo que no cuadre se corrige en esta spec, si es documentación, o se anota en su backlog, y el HTML lo muestra.

**Diseño:**
- un solo fichero, sin recursos externos;
- índice lateral (arriba en móvil);
- diagramas en SVG dentro del propio HTML;
- tema claro y oscuro (sigue el del sistema y tiene un botón);
- legible a 375 px sin scroll horizontal; en español.

**También incluye:**
- la referencia en `README.md`, `CLAUDE.md` e inventario de `ARQUITECTURA.md`;
- en el skill `documentar-cambios` y en §12, que un cambio de arquitectura se refleja también en el HTML.

**No incluye:**
- Datos personales: ningún valor de peso, salud, ritmos reales de actividades ni resultados. Se explican la lógica y los formatos; los ejemplos son inventados o genéricos.
- Generar el HTML automáticamente desde `ARQUITECTURA.md` (backlog B1).
- Sustituir `ARQUITECTURA.md`: sigue siendo la referencia que se edita en cada cambio.

## Criterios de aceptación

- [x] CA1 — El HTML abre sin errores de consola en escritorio y en móvil (375 px), sin scroll horizontal, y el tema oscuro se aplica.
- [x] CA2 — No carga nada de fuera (ningún `http`, `src` ni `@import` externo) y funciona abriéndolo como fichero.
- [x] CA3 — Cada enlace interno del índice lleva a una sección que existe.
- [x] CA4 — Aparecen todos los ficheros del proyecto que hay en git (`.py`, `.js`, `.bat`, `.json` de código, `ui/`, `scripts/`), comprobado con un script contra `git ls-files`.
- [x] CA5 — Lo que dice coincide con el código: modos de `comprobar.py`, pestañas, secciones de `plan.json`, campos de `PL`, huecos de plantillas y skills, comprobado contra el código con un script.
- [x] CA6 — No contiene datos personales concretos (búsqueda de pesos, FC, tiempos y fechas de actividades reales).
- [x] CA8 — La auditoría del SDD se ejecuta con un script reproducible y su resultado (spec por spec) está en el HTML; cada discrepancia encontrada está corregida o anotada en el backlog.
- [x] CA7 — `README.md`, `CLAUDE.md`, `ARQUITECTURA.md` y el skill `documentar-cambios` lo mencionan.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **Fichero:** `docs/ingenieria-inversa.html`, escrito a mano a partir del código y de `ARQUITECTURA.md`. CSS y JS mínimos dentro del propio fichero: solo el botón de tema y el resaltado del índice.
- **Diagramas:** SVG con las variables de color del tema, para que se lean en claro y en oscuro.
- **Comprobaciones de CA4 y CA5:** script en el scratchpad que lee el HTML y lo cruza con:
  - `git ls-files`;
  - los modos de `comprobar.py`;
  - las pestañas de `build_dashboard.py`;
  - las claves de `plan.json`;
  - `HUECOS`;
  - las carpetas de `.claude/skills/`.
- **Descartado:**
  - publicarlo en una web: el repositorio es privado;
  - generarlo desde `ARQUITECTURA.md` en esta spec: hace falta un conversor de Markdown y los diagramas no salen del texto.

## Riesgos y datos sensibles

- **Que se quede desactualizado** frente a `ARQUITECTURA.md`. Se mitiga así:
  - el skill `documentar-cambios` y §12 lo incluyen;
  - el HTML dice en la cabecera la fecha y la spec con la que se escribió;
  - backlog B1 propone generarlo o comprobarlo automáticamente.
- **Datos de salud:** el HTML no lee `data/` ni el dashboard; CA6 lo comprueba.
- El repositorio sigue siendo privado; el HTML no se publica fuera.

## Verificación

- CA1 y CA3: navegador del panel en escritorio y móvil, y clic en todos los enlaces del índice desde un script.
- CA2: `grep` de `http`, `src=` y `@import`.
- CA4 a CA6: script de cruce en el scratchpad.
- CA7: lectura.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador) y aprobada.
- 2026-11-24 — el usuario pide durante el trabajo que se compruebe si el SDD está perfecto con la ingeniería inversa: se añade la sección 14 y CA8.
- 2026-11-24 — implementada y cerrada. CA1–CA8 y CA-cierre verificados. La auditoría encontró cinco desajustes de documentación (cuatro en `ARQUITECTURA.md` y uno en `specs/README.md`), corregidos en esta spec. Durante la verificación: el índice pasa arriba por debajo de 1080 px para que los diagramas quepan, y los nombres de la primera columna de las tablas no se cortan.
