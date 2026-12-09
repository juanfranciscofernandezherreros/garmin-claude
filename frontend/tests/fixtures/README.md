# Fixtures del frontend React (spec 0093, T003)

Respuestas **inventadas** de la API v1 para las pruebas del frontend. No salen de ninguna cuenta ni de la base.

`generar.py` llama a la API de verdad (`app.main.crear_app`) con repositorios en memoria y los datos inventados de las pruebas del backend, con la fecha fija 2026-12-08. No se editan a mano:

```powershell
.\.venv\Scripts\python.exe frontend\tests\fixtures\generar.py
```

Cada fichero es `{"_aviso", "estado", "cuerpo"}`; `cuerpo` es la respuesta tal cual. `errores.json` reúne en `casos` cada error que la página tiene que distinguir.

| Carpeta o fichero | Qué es |
|---|---|
| `completo/` | Todas las lecturas con datos: dashboard, vistas, notas, comidas, peso, báscula, plan, salud de la API, sincronización y comparación (comparable y no comparable) |
| `minimo/` | Sin salud, métricas, detalles, apuntes ni báscula, y sin fecha de sincronización |
| `errores.json` | Base no disponible, sin datos, validación, regla, no existe, conflicto, origen no permitido, sincronización fallida y error interno |

`frontend/tests/test_fixtures.py` comprueba que los ficheros son los que da el generador y que no llevan credenciales, identidad ni posición.
