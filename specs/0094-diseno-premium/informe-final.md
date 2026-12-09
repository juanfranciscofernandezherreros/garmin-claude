# Informe final de la spec 0094 — diseño premium del frontend

> **Corregida tras la auditoría de Codex (A-01, A-02 y A-03), APROBADA sobre 2818914 y cerrada de nuevo.** La implementación está en `main`. Se añadió la revisión de accesibilidad (`evidencias/accesibilidad.md`) y se corrigieron encabezados, foco, diálogo y tamaño táctil; el lector de pantalla real (Narrador y Chrome) lo probó el propietario: cinco puntos «bien» (P6 y T040 hechos) y la spec vuelve a estar `cerrada`.

Rama `feature/0094-diseno-premium`, **sin push ni PR** (esperan el «pásalo» del propietario y la auditoría de Codex).

## Referencia y capturas
- Referencia: `referencias/hoy-escritorio-oscuro.png`. Aprobadas por el propietario: Hoy en oscuro (T015), en claro y en móvil (`referencias/aprobada-*.png`).
- 180 capturas (10 pestañas × 9 tamaños × 2 temas) con `frontend/tests/visual/capturar-react.mjs`, sin errores de consola ni scroll horizontal; solo las de Hoy van en git por tamaño (44 MB el conjunto).

## Qué cambia
- Tokens y temas (`tokens.css`, `theme.css`), Inter 4.1 local con licencia (subconjunto Latin de 59 KB, incrustada en el HTML sin conexión), barra lateral, cabecera y navegación móvil (Hoy, Agenda, Actividad, Forma, Más).
- Componentes nuevos: `KpiCard`, `AlEntrarEnPantalla`, `KpiRow`, `SemanaActual`, `iconos.ts`; `Card`, `Metric`, `AppLayout` y `SyncButton` rehechos.
- Hoy: seis indicadores, entrenamiento del día, semana actual, evolución de la forma y próxima competición. Las demás pestañas toman el estilo común.
- Solo `frontend/`, `docs/` (documentación y su generador, que ya no lee la fuente como texto) y `specs/0094-diseno-premium/`. Sin cambios en backend, API, Cordova, Android ni Connect IQ. Sin dependencias nuevas (la fuente es un fichero local).

## Huecos de datos (no inventados)
Sin series de carga aguda/crónica, porcentaje de recuperación, serie de Body Battery, zona/ritmo/duración de sesión ni progreso de semanas del plan (`research.md`).

## Verificación ejecutada
typecheck, lint, format:check, 106 pruebas, 42 e2e con axe (incluye `tema.spec.ts`), `build`, `build:offline` y `file://` sin peticiones; `comprobar.py specs`, `topologia`, `contrato`, `docs` y `git` en OK. **Ejecutado después, en la corrección**: `comprobar.py ci` (18/18 obligatorias). **No ejecutado**: el generador del dashboard, nada de Cordova/Android/Connect IQ, ni grabación del lector de pantalla (lo probó el propietario; resultado en `evidencias/accesibilidad.md`).

## Rendimiento (SC-009)
`evidencias/rendimiento.md`. Mejoran arranque (−41 %), cambio de pestaña (−95 %), primera gráfica (−99 %) y memoria (−5 %). Siguen peor la carga con datos (+88 %), el filtrado (+45 %, ruidoso) y los bytes (+14 %): **aceptado por el propietario** el 2026-12-09.

## Pendientes (spec.md, P7–P8)
Comparación de imágenes automática, y rediseño a medida del resto de pestañas.

## Riesgos
Las apps nativas y la APK no reciben este diseño (fuera de alcance); el diseño solo se ve en la web.
