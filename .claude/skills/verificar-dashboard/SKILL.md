---
name: verificar-dashboard
description: Comprueba en el navegador que dashboard.html carga sin errores, que las pestañas funcionan y que la vista móvil no tiene scroll horizontal. Úsalo después de regenerar el dashboard o cambiar código de interfaz.
---

# Verificar el dashboard

## Cuándo usarlo

- Después de regenerar `dashboard.html`.
- Después de cambiar `build_dashboard.py` (plantilla, pestañas o renders), `ui/mobile.js` o `ui/mobile.css`.
- Antes de decirle al usuario que un cambio de interfaz está hecho.

## Pasos

0. **Comprobación automática primero.** `build_dashboard.py` ya la ejecuta al terminar. Si quieres repetirla:

   ```powershell
   .\.venv\Scripts\python.exe comprobar.py dashboard
   ```

   Comprueba la sintaxis del JavaScript con Node (incluidas declaraciones duplicadas, también entre bloques), que los datos incrustados son JSON válido y que cada pestaña tiene contenedor y función de pintado. Si da `ERROR`, corrígelo antes de abrir el navegador. Lo que **no** comprueba es que las pestañas muestren contenido al ejecutarse: eso es lo que hacen los pasos siguientes.

1. Arranca el servidor local si no está:

   Usa `preview_start` con el nombre `dashboard` (está en `.claude/launch.json`, puerto 8765). No lances el servidor desde Bash.

2. Carga la página y busca errores de JavaScript:

   - Navega a `http://localhost:8765/dashboard.html?v=N`. Cambia `N` en cada prueba para evitar la caché.
   - Lee la consola con `read_console_messages` y `onlyErrors: true`.
   - Un error `Identifier '...' has already been declared` significa que hay una función o constante duplicada en el `<script>`. Búscala con Grep y elimina la copia que sobra.

3. Recorre las pestañas y comprueba que cada una tiene contenido:

   ```javascript
   [...document.querySelectorAll('#tabs button')].map(b => {
     b.click();
     return b.dataset.t + ': ' + document.querySelector('#' + b.dataset.t).innerText.length + ' caracteres';
   })
   ```

   Ninguna pestaña debería estar vacía. Si la pestaña es «Agenda», comprueba que hay tarjetas: `document.querySelectorAll('#ag .ag').length`.

4. Móvil: cambia a la vista móvil con `resize_window` (preset `mobile`), recarga y comprueba:

   - `document.documentElement.scrollWidth === innerWidth` (sin scroll horizontal).
   - La barra inferior (`#bnav`) aparece y su botón activo tiene la clase `on`.

   Vuelve a escritorio con `resize_window` (preset `desktop`) al terminar.

5. Captura una imagen con `computer` (`screenshot`) de lo que hayas cambiado, para enseñar el resultado.

## Qué informar

- Si no hay errores de consola, dilo.
- Si hay errores, cópialos literales y di si los has corregido.
- Si no pudiste comprobar algo (por ejemplo, el móvil), dilo explícitamente.

No pegues en el chat datos concretos de salud ni de peso: basta con describir la pantalla.
