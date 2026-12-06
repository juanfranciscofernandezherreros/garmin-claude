# 0075 — Conexión cortada por el navegador, sin traza en la ventana (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-12-06
- **Tipo:** corrección
- **Afecta a:** `notas_local.py` (`Manejador._responder`, `Servidor`), `comprobar.py servidor`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Cuando el navegador corta la conexión mientras `notas_local.py` le envía el dashboard (recargar, cambiar de página, una petición repetida), la escritura falla con `ConnectionAbortedError` (WinError 10053). `_servir` lo trata como un error y vuelve a escribir un 500 por la misma conexión muerta, lo que falla otra vez, y la ventana del dashboard se llena de trazas largas. No se pierde nada, pero parece una avería.

## Objetivo

Si el navegador ya ha cortado, el programa no intenta contestarle y no escribe nada en la ventana. El resto de errores se siguen tratando igual que hoy.

## Alcance

**Incluye:**
- En `Manejador._responder`, si el envío falla porque el cliente ha cortado (`ConnectionAbortedError`, `ConnectionResetError`, `BrokenPipeError`), se cierra la conexión sin más y no se lanza el error.
- En `Servidor`, `handle_error` no imprime la traza para esos mismos tres errores (por ejemplo, si el corte llega mientras se lee la petición). Para cualquier otro error, sigue imprimiéndola como hoy.
- Un caso nuevo en `comprobar.py servidor`: un cliente que pide el dashboard y corta sin leer no provoca traza ni deja el servidor sin responder a la petición siguiente.

**No incluye:**
- Hacer más pequeña o más rápida la página (4 MB).
- Cambiar las respuestas de error (403, 404, 500, 503) ni lo que dicen.
- Atrapar otros errores de conexión, como `ConnectionRefusedError` de Supabase: ese sigue siendo un error de verdad.

## Criterios de aceptación

- [x] CA1 — Si un cliente corta la conexión mientras se le envía la respuesta, `notas_local.py` no escribe ninguna traza ni el texto «Exception occurred during processing» en la salida de errores.
- [x] CA2 — Después de ese corte, el servidor sigue respondiendo bien a una petición nueva.
- [x] CA3 — Un error que no sea de conexión cortada sigue devolviendo el 500 con el mensaje de siempre, sin detalles de la conexión.
- [x] CA4 — `comprobar.py servidor` prueba CA1 y CA2 y sale en OK, y la generación (`build_dashboard.py`) sigue con todo en OK.
- [x] CA5 — `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md` y `docs/fuente/historial.json` al día, y `docs/ingenieria-inversa.html` regenerado.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `_responder`: el envío (`send_response` … `wfile.write`) va dentro de un `try` que solo atrapa `ConnectionAbortedError`, `ConnectionResetError` y `BrokenPipeError` (una tupla `CORTADA` en el módulo); en ese caso pone `self.close_connection = True` y vuelve. Así `_servir` no ve el error y no intenta el 500.
- `Servidor.handle_error(request, client_address)`: si la excepción en curso (`sys.exc_info()`) es de `CORTADA`, no hace nada; si no, llama al de la clase base.
- **Descartado:** atrapar `ConnectionError` entero en `_servir`. Incluye `ConnectionRefusedError`, que puede venir de Supabase y debe seguir saliendo como error.

## Riesgos y datos sensibles

- Esconder un error real: se limita a los tres tipos que solo puede producir el socket del cliente, y solo en el envío y en `handle_error`.
- No se registra nada nuevo: ni direcciones ni contenido (regla `privacidad.md`).

## Verificación

- `.\.venv\Scripts\python.exe comprobar.py servidor`: el caso nuevo abre un socket, pide `/` con las cabeceras correctas, lo cierra sin leer con `SO_LINGER` a 0 (corte inmediato), comprueba con la salida de errores capturada que no aparece ninguna traza y que una petición siguiente responde.
- `build_dashboard.py` sin sincronizar: todo en OK.
- En el dashboard real: recargar varias veces seguidas y ver que la ventana de `Abrir dashboard.bat` no muestra trazas.

## Registro de cambios de la spec

- 2026-12-06 — creada como borrador a petición del usuario, tras ver las trazas en la ventana del dashboard.
- 2026-12-06 — aprobada por el usuario.
- 2026-12-06 — implementada, verificada y cerrada. La prueba simula una generación lenta (como la real) y un corte antes del envío: es el caso que reproduce la traza.
