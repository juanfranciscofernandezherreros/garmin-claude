# Plan de tareas — 0059

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Esqueleto `connectiq/`: `manifest.xml` (watch-app con glance, `fr255`/`fr255m`, sin permisos, `minApiLevel` comprobado en el SDK), `monkey.jungle`, `resources/` (textos e icono) y `.gitignore` | CA1, CA9 | — | hecha |
| T2 | `build_dashboard.py`: `datos_reloj()` escribe `reloj.json` (días de la semana actual a +4, Resumen, cumplimiento, carreras, forma) y `hoy.json` para la vista rápida, recortados y con números ya formateados | CA2, CA5 | — | hecha |
| T3 | Monkey C: `Datos.mc`, vista rápida, menú, Hoy, Resumen, Semana, Sesión, Carreras y Forma, con navegación y casos sin datos | CA4, CA6 | — | hecha (compila y arranca; las pantallas se revisan en T5) |
| T4 | `connectiq/compilar.ps1` y `connectiq/README.md`: SDK, Java, clave fuera del repositorio, mensajes cuando falta algo; regla `lanzadores.md` | CA3, CA10 | — | hecha |
| T5 | Prueba en el simulador `fr255`: capturas de cada pantalla, comparación con el dashboard, casos vacíos con un `reloj.json` de prueba y memoria anotada | CA4, CA5, CA6, CA7 | — | en curso: vista rápida y Hoy en el simulador, y la app entera en el reloj del usuario; falta CA6 (casos sin datos) |
| T6 | `comprobar.py connectiq` (estructura, manifiesto, formato y tamaño de `reloj.json`, sin peso ni actividades, en `.gitignore`) y regla `connectiq.md` | CA10 | — | hecha |
| T7 | Instalación en el reloj por USB (la hace el usuario) | CA8 | — | hecha |
| T8 | Documentación: `CLAUDE.md`, README, ARQUITECTURA, CHANGELOG, `docs/criterios.md`, `docs/fuente/` y `python docs/generar.py` | CA11 | — | en curso (falta `docs/criterios.md` e historial al cerrar) |
| T9 | Cierre: backlog de esta spec revisado | CA-cierre | — | pendiente |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
