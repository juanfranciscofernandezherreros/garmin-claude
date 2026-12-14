# Peso y báscula

Se aplica siempre. Cuando el usuario diga su peso («hoy 78,4») o pase los datos de la báscula (texto, lista o foto), se apuntan **siempre igual** (spec 0061).

## Cómo se guarda

- Siempre con `backend\app\cli\datos.py bascula AAAA-MM-DD campo=valor …` (spec 0060). Nunca con SQL directo ni con `backend\app\cli\datos.py peso`: `bascula` ya guarda el peso también como pesaje a mano, en la misma transacción.
- Si solo da el peso: `peso=` y nada más. Los campos que no se dan se conservan.
- **Fecha:** la de hoy, salvo que diga otra («ayer», «el lunes»). Nunca una fecha futura.
- **Campos**, con estos nombres: `peso` (kg), `imc` (el que da la báscula; no se calcula), `puntuacion`, `grasa` (%), `grasa_perder` (kg), `agua` (%), `visceral`, `osea` (kg), `musculo` (kg), `proteina` (%), `basal` (kcal), `edad`. Coma o punto decimal. Un valor que la báscula no da, no se inventa.
- Con `.venv`: `.\.venv\Scripts\python.exe backend\app\cli\datos.py bascula …`, desde la carpeta principal del proyecto.

## Antes de guardar

1. Lee la última medición con `backend\app\cli\datos.py basculas`.
2. Enseña en una tabla cómo has leído cada valor (sobre todo si viene de una foto).
3. Si el peso cambia más de 1,5 kg o la grasa más de 2 puntos respecto a la anterior, o algún valor no se lee bien, **pregunta** antes de guardar. Si no, guarda sin pedir confirmación.

## Después

- No hace falta regenerar nada: la web lee la base por la API (spec 0095). No sincronices Garmin.
- Di que se ve en la pestaña **Peso** al recargar el dashboard, con la diferencia respecto a la medición anterior en una frase.
- No es un cambio del proyecto: no necesita spec ni entrada en `CHANGELOG.md`.

## Privacidad

- Los valores no van a commits, specs, backlog, changelog, README ni a ningún servicio externo (regla `privacidad.md`).
- Para hablar de la evolución, usa diferencias y tendencias, no copies la tabla de mediciones a ningún fichero del proyecto.
