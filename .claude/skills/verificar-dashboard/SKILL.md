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
   .\.venv\Scripts\python.exe comprobar.py navegador
   ```

   - `dashboard` comprueba sin ejecutar la página: sintaxis del JavaScript con Node (incluidas declaraciones duplicadas, también entre bloques), JSON incrustado y que cada pestaña tiene contenedor y función de pintado.
   - `navegador` (specs 0016 y 0020) abre la página en Edge o Chrome sin ventana, en escritorio, en móvil y en escritorio con tema oscuro, pulsa cada pestaña y abre la ficha de hoy. Da error con excepciones o `console.error`, pestañas vacías, gráficas sin dibujar, `undefined`/`NaN`/`[object Object]` en pantalla, scroll horizontal en móvil o un tema oscuro que no se aplica.

   Si alguna da `ERROR`, corrígelo antes de seguir. Con las dos en `OK`, los pasos 1–4 son una **segunda comprobación**: hazlos cuando cambies el diseño, el tema o una gráfica, o si `navegador` dio un aviso (sin Edge/Chrome o sin Node). El paso 5 (captura) sigue siendo necesario para enseñar un cambio visual.

1. Arranca el servidor local si no está:

   Usa `preview_start` con el nombre `dashboard` (está en `.claude/launch.json`, puerto 5180). No lances el servidor desde Bash.

2. Carga la página y busca errores de JavaScript:

   - Navega a `http://localhost:5180/dashboard.html?v=N`. Cambia `N` en cada prueba para evitar la caché.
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
