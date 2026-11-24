# 0016 — Comprobación automática en un navegador sin ventana (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad (herramienta de comprobación)
- **Resuelve:** 0005/B1 (comprobar en un navegador sin ventana que cada pestaña tiene contenido al ejecutarse)
- **Afecta a:** `comprobar.py` (modo nuevo `navegador`), script nuevo `comprobar_navegador.js`, `build_dashboard.py` (lo llama al terminar), skill `verificar-dashboard`, `ARQUITECTURA.md`, `README.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

`comprobar.py dashboard` revisa el HTML sin ejecutarlo: sintaxis del JavaScript, JSON incrustado y pestañas conectadas. No detecta los fallos que solo aparecen **al ejecutar la página**:
- una excepción al pintar una pestaña, que la deja vacía;
- textos como `undefined` o `NaN`, que salen cuando el código lee un campo que no existe (lo que pasó en la spec 0014);
- scroll horizontal en móvil.

Hoy eso se comprueba a mano en el navegador del panel, siguiendo el skill `verificar-dashboard`.

## Objetivo

Al generar el dashboard, una comprobación abre la página en un navegador sin ventana, pasa por todas las pestañas en escritorio y en móvil, y avisa con un mensaje claro si algo falla.

## Alcance

**Incluye:**
- **`comprobar_navegador.js`** (Node, sin dependencias: usa el WebSocket que ya trae Node 26):
  - se conecta a Edge o Chrome en modo sin ventana mediante su protocolo de depuración;
  - abre `dashboard.html` como fichero local;
  - pulsa cada pestaña, en escritorio (1280 px) y en móvil (375 px);
  - abre la ficha del día de hoy desde el calendario.
- **Comprueba**, y da error si falla:
  - ninguna excepción de JavaScript ni `console.error`;
  - cada pestaña visible y con contenido (un mínimo de texto);
  - ningún `undefined`, `NaN` ni `[object Object]` en el texto visible;
  - en móvil, sin scroll horizontal en ninguna pestaña;
  - la ficha del día se abre y tiene «Qué hacer».
- **`comprobar.py navegador [ruta]`:**
  - busca Edge (o Chrome) y Node, y arranca el navegador con un puerto libre y un perfil temporal, que borra al terminar;
  - ejecuta el script e informa con el mismo formato que los otros modos (`ERROR` / `AVISO`, código 1 si hay errores).
  - Si no encuentra navegador o Node, da **aviso** (no error) y sale con 0, como ya hace `dashboard` sin Node.
- **`build_dashboard.py`** la ejecuta al terminar, después de `comprobar.py dashboard`. Si falla, el código de salida es 1 (el `.bat` ya muestra el error y se pausa).
- Skill `verificar-dashboard`: el paso 0 incluye el modo `navegador`, y se explica qué sigue siendo manual (aspecto visual y capturas).
- `ARQUITECTURA.md` (inventario y §10), `README.md` (se menciona la comprobación) y `CHANGELOG.md`. `comprobar_navegador.js` no es Python, así que no entra en la regla `python.md`.

**No incluye:**
- Capturas de pantalla ni comparación visual.
- Probar el tema oscuro, las gráficas una a una o cada día del calendario.
- Instalar nada (ni Playwright ni Puppeteer).
- Sustituir la verificación visual del skill: sigue haciendo falta para cambios de diseño.

## Criterios de aceptación

- [x] CA1 — `comprobar.py navegador` pasa con el dashboard actual, en escritorio y en móvil, y dice cuántas pestañas ha revisado.
- [x] CA2 — Detecta con su mensaje cada uno de estos fallos provocados en una **copia** de `dashboard.html`: excepción al pintar una pestaña, pestaña vacía, `undefined` en el texto, `NaN` en el texto y scroll horizontal en móvil.
- [x] CA3 — Sin navegador o sin Node da aviso y código 0. Probado ocultando la ruta del navegador.
- [x] CA4 — No deja procesos del navegador abiertos ni el perfil temporal, ni cuando falla (comprobado listando procesos y la carpeta temporal).
- [x] CA5 — `build_dashboard.py` la ejecuta al terminar; una generación completa tarda como mucho unos 10 s más que ahora.
- [x] CA6 — No accede a la red: abre un fichero local y el navegador arranca sin extensiones, sin sincronización y sin otras páginas.
- [x] CA7 — Skill `verificar-dashboard`, `ARQUITECTURA.md` y `README.md` lo explican.
- [x] CA8 — `0005/B1` queda `hecho (spec 0016, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```
build_dashboard.py → comprobar.dashboard() → comprobar.navegador()
                                              ├─ busca msedge.exe / chrome.exe y node
                                              ├─ arranca: --headless=new --remote-debugging-port=<libre>
                                              │           --user-data-dir=<temporal> --no-first-run
                                              │           --disable-extensions --disable-sync about:blank
                                              ├─ node comprobar_navegador.js <puerto> <file:///…/dashboard.html>
                                              │     (protocolo de depuración por WebSocket; devuelve JSON con errores y avisos)
                                              └─ cierra el navegador y borra el perfil (siempre, con try/finally)
```

- **Por qué Node y no Python:** Python no trae cliente WebSocket en la biblioteca estándar y no quiero añadir dependencias. Node 26 sí lo trae, y `comprobar.py` ya usa Node.
- **Cómo se pulsan las pestañas:** igual que una persona, con `click()` en los botones de `#tabs`. No se llama a funciones internas, para probar lo que ve el usuario.
- **Envoltorio de tablas de `ui/mobile.js`:** no afecta, porque se comprueba el texto y no el HTML exacto.
- **Tiempo máximo:** 30 s; si se pasa, error con el paso en el que estaba.
- **`undefined`/`NaN`:** se buscan como palabra suelta en el texto visible. Si al implementar aparece algún uso legítimo, se vuelve a la spec.
- **Descartado:** Playwright o Puppeteer (instalan un navegador de varios cientos de MB) y `--dump-dom` (no permite pulsar pestañas).

## Riesgos y datos sensibles

- **Procesos colgados** si el script falla a mitad: `try/finally` que mata el proceso y borra el perfil; lo comprueba CA4.
- **Generación más lenta:** se mide (CA5). Si pasa de unos 10 s, se vuelve a la spec para hacerla opcional.
- **Falsos positivos** (`NaN` legítimo, un texto corto en una pestaña sin datos): se ajustan los umbrales con el dashboard real antes de cerrar; si una pestaña puede estar vacía con datos reales, da aviso en vez de error.
- **Datos de salud:** el dashboard se abre solo en local, en un perfil temporal que se borra. Los mensajes de error no copian texto de la página más allá de unas pocas palabras de contexto.

## Verificación

- CA1: ejecutar con el dashboard real.
- CA2: cinco copias rotas en el scratchpad (cada una con un fallo inyectado en el JS o el CSS) y `comprobar.py navegador <copia>`.
- CA3: variable de entorno para forzar «sin navegador» solo en la prueba, o `PATH` sin Node.
- CA4: `tasklist` antes y después, y la carpeta temporal.
- CA5: medir `build_dashboard.py` antes y después.
- CA7: lectura.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada, implementada y cerrada. CA1–CA8 y CA-cierre verificados. Ajustes durante la implementación: la búsqueda de `undefined`/`NaN` no distingue mayúsculas (títulos en mayúsculas por CSS) y el scroll en móvil se compara con el ancho fijo de la vista. CA6 se cumple por cómo arranca el navegador (fichero local, sin extensiones, sin sincronización, sin red en segundo plano ni actualizaciones de componentes). Se añadió una sexta prueba: página colgada.
