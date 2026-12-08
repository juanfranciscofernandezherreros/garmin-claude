# Fixtures de la spec 0089

Datos **sintéticos** para las pruebas del backend. Ningún fichero sale de una cuenta real ni de la base de datos.

| Fichero | Qué representa | Se usa en |
|---|---|---|
| `dashboard.json` | Forma de `DashboardResponse` (`/api/v1/dashboard`) | T022, T023 |
| `plan.json` | Plan mínimo válido (carreras, semanas, días, textos) | T027, T032 |
| `actividades.json` | Actividades con id, fecha, tipo, distancia y pulso | T014, T030 |
| `notas.json` | Notas de prueba | T017, T022 |
| `comidas.json` | Comidas de prueba | T017, T022 |
| `sincronizacion.json` | Solo recuentos de sincronización, sin payload de Garmin | T031, T032 |
| `snapshots.json` | Snapshots offline y del reloj con `version` | T034, T039 |

Reglas:
- Cada fichero lleva un campo `_aviso` que dice que es sintético.
- No copiar nunca valores de la base real ni de `data/`.
- Las formas definitivas se alinean con `contracts/api-v1.md` y `data-model.md` al implementar cada tarea; hasta entonces son mínimas.
