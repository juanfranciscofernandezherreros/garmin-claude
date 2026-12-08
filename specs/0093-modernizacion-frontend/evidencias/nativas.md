# App nativa y reloj (spec 0093, T050 y T051)

**Fecha**: 2026-12-09 · Datos inventados, generados en la copia de trabajo y borrados después. No se ha compilado ni instalado nada.

| Comprobación | Resultado |
|---|---|
| `comprobar.py android` | OK; 48 de 57 tarjetas en la app nativa |
| `comprobar.py connectiq` | OK; 7 ficheros de datos, 7 días del plan |
| `backend/tests/integration/test_snapshots.py` | 8 de 8 |
| `git diff origin/main... -- android connectiq ui` | Sin cambios en esta rama |

Las 9 tarjetas pendientes en la app nativa ya lo estaban antes: Artículos, agenda de comidas, nueva nota, las cuatro de Peso y las dos de la comparación.

**Al retirar la web anterior (T060)**:

- El reloj no se ve afectado: `connectiq/` y `watch_snapshot.reloj` no usan nada de `frontend/`.
- Android sí: `comprobar.py android` lee las tarjetas de los ficheros de la web anterior y habrá que cambiarlo antes.
