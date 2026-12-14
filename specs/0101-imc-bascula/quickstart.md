# Cómo comprobarlo

Todo con datos inventados; sin base real ni Garmin.

1. Pruebas del backend: límites y redondeo de `imc`, guardar solo el IMC conservando lo demás, rechazo fuera de
   rango, diferencia y sentido de la mejora, y equivalencia de Peso.
2. PostgreSQL desechable: la migración sobre una tabla anterior con filas, dos veces; las filas no cambian.
3. `.\.venv\Scripts\python.exe comprobar.py contrato` y `comprobar.py ci`.
4. En `frontend/`: tipos, lint, Vitest, compilación y Playwright.
5. Navegador con los datos inventados de las pruebas: pestaña Peso en escritorio y a 375 px, ambos temas, sin
   scroll horizontal de la página ni errores de consola.

Tras el «pásalo», con la base real: ver «Paso a la base real» en [plan.md](plan.md) y apuntar el IMC pendiente.
