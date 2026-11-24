# 0002 — Scripts de entrenamientos como referencia versionada (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor + documentación
- **Afecta a:** `create_*.py` (5 ficheros), `.gitignore`, `ARQUITECTURA.md`, `README.md`, `CLAUDE.md`, skills `crear-entrenamiento-garmin` y `actualizar-dashboard`, regla `python.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los scripts que crean entrenamientos en Garmin están sueltos en la raíz y excluidos de git. Son el mejor ejemplo de cómo montar una sesión con la biblioteca `garminconnect`, pero no están en el repositorio ni la documentación los trata como referencia.

## Objetivo

Los scripts de entrenamientos viven en una carpeta propia, están en GitHub y la documentación los usa como plantillas para crear sesiones nuevas. Ejecutarlos por error no debe tocar la cuenta de Garmin.

## Alcance

**Incluye:**
- Mover los cinco `create_*.py` a `scripts/entrenamientos/`:
  - `create_workout_10x400.py`
  - `create_workout_300_800.py`
  - `create_club_november.py`
  - `create_club_5x1000_progresivo.py`
  - `create_zara_race.py`
- Corregir la ruta de los tokens para que apunte a la raíz del proyecto.
- Añadir una protección: el script no hace nada en Garmin salvo que se ejecute con `--ejecutar`.
- Un `scripts/entrenamientos/README.md` con qué patrón enseña cada script y cómo usarlo de plantilla.
- Quitar los `create_*.py` del `.gitignore` y subirlos.
- Actualizar todas las referencias en la documentación, los skills y las reglas.

**No incluye:**
- `assign_novablast.py`: no es un entrenamiento, es de material. Se queda donde está y fuera de git (ver backlog B1).
- Cambiar los pasos, ritmos o fechas de ningún entrenamiento.
- Ejecutar ningún script contra Garmin.

## Criterios de aceptación

- [x] CA1 — Los cinco scripts están en `scripts/entrenamientos/` y ya no en la raíz.
- [x] CA2 — Cada script localiza `.garmin_tokens` en la raíz del proyecto, no en su carpeta.
- [x] CA3 — Ejecutado sin `--ejecutar`, ningún script inicia sesión ni llama a Garmin: solo muestra qué haría y sale.
- [x] CA4 — `scripts/entrenamientos/README.md` describe cada script y cómo usarlo como plantilla.
- [x] CA5 — Los scripts están en git; `.gitignore` ya no los excluye y sigue excluyendo `assign_novablast.py`.
- [x] CA6 — Ninguna referencia de la documentación, skills o reglas apunta a la ruta antigua (`create_*.py` en la raíz) ni dice que los scripts no están en git.
- [x] CA7 — `ARQUITECTURA.md` y `CHANGELOG.md` recogen el cambio.

## Diseño

- **Ruta de tokens:** `ROOT = Path(__file__).resolve().parents[2]` y `ROOT / ".garmin_tokens"`.
- **Protección:** al principio de cada script, antes de iniciar sesión:

  ```python
  import sys
  if "--ejecutar" not in sys.argv:
      sys.exit("Script de referencia. No se ha tocado Garmin. Para ejecutarlo de verdad: python <script> --ejecutar")
  ```

  Los IDs de entrenamientos antiguos que borran (`ANTERIOR`, `ANTERIORES`, la lista de `create_club_november.py`) se mantienen como ejemplo, con un comentario de que son de entrenamientos ya borrados y no deben reutilizarse.
- **Carpeta:** `scripts/entrenamientos/` deja sitio para otros tipos de scripts en `scripts/` más adelante.
- **Skill `crear-entrenamiento-garmin`:** las plantillas pasan a la nueva ruta. Un script nuevo se crea en esa carpeta, con la misma protección.

## Riesgos y datos sensibles

- **Borrados en Garmin:** cuatro scripts borran entrenamientos por ID al empezar. La protección `--ejecutar` evita que una ejecución accidental toque la cuenta (CA3).
- **IDs de entrenamientos:** son identificadores de la cuenta, no credenciales. El repositorio es privado. Se dejan como ejemplo y se señalan como obsoletos.
- **Sin pruebas contra Garmin:** no se ejecutará ningún script con `--ejecutar`. La verificación de CA3 se hace sin esa opción.

## Verificación

- CA1, CA5: `git ls-files scripts/entrenamientos` y `ls` de la raíz.
- CA2: lectura del código de cada script.
- CA3: ejecutar cada script sin `--ejecutar` y comprobar que sale con el mensaje y sin llamadas a Garmin.
- CA4: lectura del README de la carpeta.
- CA6: búsqueda de `create_` en `*.md`, skills, reglas y `.gitignore`.
- CA7: lectura de las entradas.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada por el usuario e implementada.
- 2026-11-24 — durante T2 la primera versión de la protección tenía un error de sintaxis (saltos de línea mal escapados); se corrigió antes de verificar.
- 2026-11-24 — cerrada. CA1–CA7 verificados. Ningún script se ejecutó con `--ejecutar`.
