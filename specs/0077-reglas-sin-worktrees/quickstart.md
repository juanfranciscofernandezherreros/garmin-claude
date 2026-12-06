# Cómo comprobarlo: La comprobación de reglas no mira las copias de trabajo

Con el Python del `.venv` de la carpeta principal. Ninguna prueba sincroniza con Garmin ni toca Supabase, salvo la generación del paso 4, que lee los datos guardados.

## 1. Reproducir el fallo y el arreglo (SC-001)

En una carpeta temporal, fuera del proyecto:

1. Copiar `.claude/rules/` y los `.py` y `.bat` del proyecto (o el proyecto entero sin `.venv`).
2. Crear `.claude/worktrees/copia-falsa/` con un `.py` cualquiera (por ejemplo `otro.py`) y un `.bat`.
3. Llamar a `comprobar.reglas(<carpeta temporal>)`.

**Esperado**: con el código de antes, errores por `.claude/worktrees/copia-falsa/…`; con el arreglo, `reglas: OK` y el mismo número de ficheros `.py`/`.bat` que sin la copia falsa.

## 1b. En la carpeta principal real, sin pasar a main (SC-001 y SC-003)

Desde la copia de trabajo de la sesión, con el código nuevo, apuntando a la carpeta principal (solo lee):

```powershell
C:\Develop\garmin-claude\.venv\Scripts\python.exe -c "import comprobar; comprobar.reglas(r'C:\Develop\garmin-claude'); comprobar.specs(r'C:\Develop\garmin-claude\specs')"
```

**Esperado**: `reglas: OK` y `specs: OK` aunque haya copias en `.claude/worktrees/`, y ningún fichero de esas copias en la salida. Anotar el número de ficheros `.py`/`.bat` para el paso 3.

## 2. Seguir detectando lo que falta (SC-002)

En la misma carpeta temporal, añadir `nuevo_sin_regla.py` en la raíz y volver a llamar a `comprobar.reglas(...)`.

**Esperado**: exactamente 1 error, el de `nuevo_sin_regla.py`. Al quitarlo, 0. Lo mismo con un `.bat` sin regla.

## 2b. Spec de Spec Kit a medio hacer (SC-005)

En una carpeta `specs` temporal: `0001-a/` con `spec.md` (`**Estado**: en curso`) y `plan.md`, sin `tasks.md`. `comprobar.specs(...)` da 0 errores. Con `**Estado**: cerrada`, da 1 («cerrada sin tasks.md»).

## 3. Desde la copia de trabajo de la sesión (FR-004)

```powershell
C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py specs
```

**Esperado**: `specs`, `reglas` y `docs` en OK, con el mismo número de ficheros `.py`/`.bat` que el paso 1b.

## 4. Generación (SC-004)

`build_dashboard.py` sin sincronizar: `plan`, `coherencia`, `dashboard`, `navegador` y `servidor` en OK.

## 5. Desde la carpeta principal, tras pasarlo a main (confirmación)

```powershell
Set-Location C:\Develop\garmin-claude
.\.venv\Scripts\python.exe comprobar.py specs
```

**Esperado**: `specs`, `reglas` y `docs` en OK, aunque haya copias en `.claude/worktrees/`.
