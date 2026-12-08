# Validación del cambio a la web de React (spec 0093)

**Fecha**: 2026-12-09 · Windows 11, Node 26.13, npm 11.20, Edge 158. Solo datos inventados. **La spec no está cerrada.**

## Ejecutado y superado

| Comprobación | Resultado |
|---|---|
| `npm ci` | 303 paquetes |
| `api:check`, `typecheck`, `lint`, `format:check` | OK |
| `npx vitest run` | 60 de 60 |
| `npm run build` y `build:offline` | OK (aviso de tamaño: ~1 MB, ~340 KB comprimido) |
| `npx playwright test` | 19 de 19, con axe en claro y oscuro |
| `comprobar.py ci` | 17 de 18 obligatorias en OK (ver abajo) |
| Generación a un destino temporal (`generar_dashboard.pagina` y `html_apk`) | `dashboard` y `navegador` OK en `dashboard.html` y en el de la APK, abiertos con `file://` |
| La web conectada de `montaje.py` contra la API de verdad con repositorios en memoria | Diez pestañas a 375 px sin desbordamiento ni errores de consola, nota creada y sincronización (falsa) |
| `comprobar.py android` y `connectiq` con datos inventados | OK; en Android, 48 de 57 tarjetas en la app nativa (aviso ya conocido) |

La generación no llamó a `main()` del generador: no leyó la base ni `.env`, no sincronizó, no escribió en Garmin y no tocó ningún `dashboard.html`.

## Falla

- **`backend`** (1 de 215): `backend/tests/golden/test_referencia.py`, `test_salida_igual_a_la_referencia`. El 08/12 pasaban las 215; el 09/12 falla porque el resumen del entrenador usa la fecha del día y la referencia guardada es la del 08/12. Ni la prueba ni los cálculos han cambiado en esta rama. **Hará fallar la CI de la PR** (y la de `main`) hasta que se fije la fecha en la referencia, en un cambio aparte.
- **SC-007 (rendimiento)**: no se cumple; ver `rendimiento-final.md`. Excepción aprobada por el propietario el 2026-12-09.

## No ejecutado

- CI en GitHub: el flujo nuevo no se ha ejecutado ni se ha validado su YAML en local; `npm ci`, las pruebas y Playwright no se han probado en Linux.
- `npm audit` (solo en CI).
- La base y los datos reales, `generar_dashboard.py` completo, los `.bat` sobre la instalación, compilar o instalar las apps, la APK en un móvil (WebView, botón «atrás») y el reloj.
- Revisión manual de accesibilidad (teclado, lector de pantalla) y capturas visuales de la web nueva.

## Pendiente de la spec

- Retirar la web anterior (T060): necesita la aprobación del propietario.
- T039 y T040: la web no tenía edición de peso ni de plan; no hay nada que migrar.
- La paridad de tarjetas de Android sigue leyendo los ficheros de la web anterior; habrá que cambiarla antes de retirarla.
- El resto de tareas sin marcar de `tasks.md`: tienen parte hecha o ninguna, pero no la evidencia que pide cada una.
