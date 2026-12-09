# Informe de la spec 0093 (la spec sigue en curso)

**Fecha**: 2026-12-09 · Rama `refactor/0093-modernizacion-frontend`, sin subir ni integrar. Solo datos inventados.

## Qué se ha hecho

La web del dashboard es ahora React y TypeScript, conectada a la API local y empaquetada en un solo HTML para abrirla sin conexión y para la APK. El generador y el programa local la usan; necesitan Node. Arquitectura en `ARQUITECTURA.md` §1.2 y guía en `frontend/README.md`.

Versiones del lockfile: React 19.3.1, TypeScript 5.9.3, Vite 8.4.2, Tailwind 4.3.5, TanStack Query 5.108.7, React Router 7.18.7, ECharts 6.1.0, openapi-fetch 0.17.0, Vitest 5.1.2, Playwright 1.65.2.

- **Migrado**: las diez pestañas, las fichas, la comparación (solo con conexión), notas y comidas.
- **No aplica**: edición de peso y del plan, que la web anterior no tenía.
- **Eliminado**: la web anterior (aprobado el 2026-12-09): `ensamblar.py`, páginas, componentes, estilos y pruebas, más `ui/notas.js` y `ui/comidas.js`. Se conservan los `ui/*.js` que usan la app nativa, las pruebas del backend y `comprobar.py`.

## Requisitos, tareas y pruebas

Requisitos y criterios, uno a uno, en `matriz-trazabilidad.md`. Resultados en `evidencias/validacion-final.md`. Las tareas hechas y pendientes, en `tasks.md`.

## Rendimiento, accesibilidad y seguridad

- Más lenta que la anterior (excepción a SC-007 aprobada el 2026-12-09); `evidencias/rendimiento-final.md`.
- axe sin infracciones en claro y oscuro; **sin revisión manual** con teclado completo ni lector de pantalla.
- API solo en 127.0.0.1 con las mismas defensas; sin peticiones externas; sin HTML sin escapar; `npm audit` de producción sin vulnerabilidades.

## Riesgos y deuda

1. No se ha probado con los datos reales ni en un móvil. El primer arranque tras pasarlo a `main` instala paquetes (necesita internet) y compila.
2. La CI no se ha ejecutado nunca con el flujo nuevo.
3. `backend/tests/golden/test_referencia.py` depende de la fecha y falla desde el 09/12; hará fallar la CI hasta arreglarlo aparte.
4. Volver a la web anterior ya solo es posible desde Git (`fb0c017` o antes).
5. Diferencias visuales sin aprobar (`evidencias/paridad-us2.md`).

## Para cerrar falta

- **CI** (T007, T010, T054): subir la rama.
- **Propietario** (T028, T035, T049, T057): visto bueno visual, lector de pantalla y APK en el móvil.
- **Después de lo anterior** (T059, T067, T068): diferencias aprobadas, criterios en `docs/criterios.md` (solo admite specs cerradas) y cierre.
- **T058** no se puede cumplir como está escrita: no se midió tras cada fase. Hace falta tu decisión.
