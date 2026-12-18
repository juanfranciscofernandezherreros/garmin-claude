# Especificación: Lanzadores en Python y textos de la nube

**Carpeta**: `specs/0108-lanzadores-python/`

**Creada**: 2026-12-18

**Estado**: en curso

**Petición**: «A lo mejor hay que pasarlo a Python todos los .bat» y «Arréglalo y cambia los textos... de todas formas lo quiero en Python». Decisiones del propietario en el chat: en la nube, mensajes propios de la nube; tres `.py` en la raíz que sustituyen a los `.bat`; y, al final, actualizar la Lambda de producción entera con el código de `main`.

**Aportación a la media**: indirecta; el panel de producción deja de dar instrucciones del PC y el backend de la nube queda al día, así que sincronizar y comprobar Garmin funcionan desde el móvil.

## Contexto

- En producción, cuando la API falla, el panel dice «No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat»», y el aviso de versión nueva habla de cerrar la ventana del programa. En la nube no hay programa ni `.bat`.
- Los tres lanzadores (`Abrir dashboard.bat`, `Actualizar dashboard.bat`, `run_sync.bat`) solo llaman a Python del `.venv`.
- La Lambda `garmin-claude-panel` tiene el código del 16/12 con un arreglo de una línea hecho hoy en AWS; no tiene el backend de 0106 ni de 0107.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Textos de la nube (Prioridad: P1)

En el panel de producción, los avisos no hablan de `.bat` ni de ventanas del PC.

**Prueba independiente**: con la web servida por https (nube) y por http local, provocar API sin respuesta y el aviso de versión nueva.

**Escenarios de aceptación**:

1. **Dado** el panel en la nube y la API sin respuesta, **cuando** carga una pestaña, **entonces** dice «El servidor no responde. Vuelve a intentarlo en unos minutos.».
2. **Dado** el panel en la nube y una versión nueva, **cuando** aparece el aviso, **entonces** dice «Hay una versión nueva del panel: recarga la página.».
3. **Dado** el panel en el PC, **cuando** pasa lo mismo, **entonces** el texto nombra el lanzador nuevo (`abrir_dashboard.py`), no un `.bat`.

---

### Historia 2 - Lanzadores en Python (Prioridad: P1)

Tres ficheros en la raíz sustituyen a los `.bat`, con el mismo comportamiento: `abrir_dashboard.py` (API y web, abre el navegador), `actualizar_dashboard.py` (sincroniza y baja detalles, con mensajes y pausa si falla) y `sincronizar.py` (lo mismo sin ventana ni pausas, salida a `sync_output.log`).

**Prueba independiente**: ejecutarlos con órdenes de mentira en una carpeta temporal (como la prueba actual de los `.bat`).

**Escenarios de aceptación**:

1. **Dado** un doble clic o `python abrir_dashboard.py` con cualquier Python, **cuando** arranca, **entonces** se vuelve a lanzar con el Python del `.venv` y ejecuta `servidor_local.py --abrir`.
2. **Dado** `actualizar_dashboard.py`, **cuando** falla un paso, **entonces** se para, lo dice y espera una tecla; si todo va bien, termina solo.
3. **Dado** `sincronizar.py`, **cuando** se ejecuta, **entonces** no espera nada ni abre ventanas y escribe en `sync_output.log`.
4. Ninguno usa `--borrar-eliminadas` ni genera, compila o instala nada.

---

### Historia 3 - Lambda al día (Prioridad: P2)

La Lambda de producción ejecuta el código de `main`.

**Prueba independiente**: sincronizar y «Comprobar Garmin» en producción; registros de la Lambda sin errores.

**Escenarios de aceptación**:

1. **Dado** la Lambda actualizada, **cuando** el propietario sincroniza, **entonces** termina sin errores de base.
2. **Dado** la Lambda actualizada, **cuando** pulsa «Comprobar Garmin», **entonces** responde la comprobación (spec 0107).

### Casos límite

- Sin `.venv`: el lanzador dice cómo crearlo y para.
- `servidor_local.py` reconoce como suyo el proceso del lanzador nuevo al liberar puertos (hoy busca «abrir dashboard.bat»).
- Si la Lambda nueva falla, se vuelve al paquete guardado en CloudShell.

## Requisitos *(obligatorio)*

- **FR-001**: Los avisos de API sin respuesta y de versión nueva DEBEN tener un texto para la nube (https) y otro para el PC, y ninguno nombra `.bat`.
- **FR-002**: `abrir_dashboard.py`, `actualizar_dashboard.py` y `sincronizar.py` DEBEN hacer lo mismo que los `.bat` que sustituyen, con rutas relativas a su carpeta y el Python del `.venv`.
- **FR-003**: Se borran los tres `.bat`; la regla `lanzadores.md`, `comprobar.py reglas`, la prueba de lanzadores, `servidor_local.py` y la documentación pasan a los `.py`.
- **FR-004**: La Lambda `garmin-claude-panel` se actualiza con el paquete de `infra/construir.py` del `main` resultante, sin S3 ni cambios de configuración (coste 0 €), guardando antes el código actual.

## Criterios de éxito *(obligatorio)*

- **SC-001**: En la nube ningún texto del panel nombra `.bat` ni la ventana del programa (prueba de Vitest con https y http).
- **SC-002**: La prueba de lanzadores pasa con los `.py` en Linux y Windows (órdenes de mentira).
- **SC-003**: Sincronizar y «Comprobar Garmin» funcionan en producción tras actualizar la Lambda.
- **SC-004**: `comprobar.py ci`, Vitest y `node --test app/_lib/` en OK (salvo los fallos de entorno ya conocidos).

## Datos sensibles *(obligatorio)*

- Sin datos nuevos. Los lanzadores no leen ni muestran `.env`. La clave de despliegue de GitHub, si se usa, es temporal, de solo lectura, y se borra al terminar.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|

## Registro de cambios de la spec

- 2026-12-18 — creada en borrador con las decisiones del propietario en el chat.
- 2026-12-18 — spec y plan aprobados por el propietario («Apruebo la spec y el plan»); pasa a en curso.
