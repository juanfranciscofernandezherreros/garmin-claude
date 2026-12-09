# Informe de implementación (spec 0094) — en curso

Estado: implementación avanzada, **no cerrada**. Rama `feature/0094-diseno-premium`, sin push.

## Qué está hecho
- Referencia: `referencias/hoy-escritorio-oscuro.png`. Hoy aprobado por el propietario (T015) con las capturas de `capturas/hoy-*`.
- Estilo base (`tokens.css`, `theme.css`), Inter 4.1 local con licencia (también incrustada en el HTML sin conexión), barra lateral, cabecera y navegación móvil.
- Hoy: seis indicadores, entrenamiento del día, semana actual, evolución de la forma y próxima competición; las demás pestañas toman el estilo nuevo.
- 180 capturas (10 pestañas × 9 tamaños × 2 temas) sin errores de consola ni scroll horizontal; solo las de Hoy van en git (44 MB en total).

## Huecos de datos (no inventados)
Sin series de carga aguda/crónica, porcentaje de recuperación, serie de Body Battery, zona/ritmo/duración de la sesión ni progreso de semanas del plan. Detalle en `research.md`.

## Verificación ejecutada
typecheck, lint, formato, 106 pruebas, 40 e2e con axe, `build:offline`, `comprobar.py specs`, `topologia`, `contrato` y `docs`: OK. No se ha ejecutado `comprobar.py ci`, el generador del dashboard ni nada de Cordova, Android o Connect IQ.

## Rendimiento (SC-009)
Ver `evidencias/rendimiento.md`. Tras optimizar (Inter reducida, gráfica bajo demanda, sin desenfoques) mejoran arranque, cambio de pestaña y primera gráfica; **siguen peor (aceptado por el propietario)** la carga con datos (+88 %) y el filtrado (+45 %, dentro del ruido). 

## Pendiente
- T016–T024, T027, T029, T030, T032, T034–T040, T041 y T045–T046: rediseño individual de cada pestaña, propuestas de claro y móvil (T036/T037, necesitan aprobación), regresión visual automática, revisión manual de accesibilidad, decisión sobre el rendimiento y cierre.
- Auditoría de Codex y aprobación final del propietario.

## Estado al cierre de esta sesión
- Aprobaciones del propietario registradas: Hoy (T015) y la regresión de rendimiento (T041).
- T016–T022 y T024 se dan por hechas con el estilo común verificado en capturas y pruebas; no hay pantallas rediseñadas una a una más allá de Hoy.
- Siguen abiertas: T023, T027, T029, T030, T032, T034–T040, T045 y T046. T036/T037 necesitan que el propietario apruebe las versiones clara y móvil de Hoy (capturas en `capturas/hoy-*-light.png` y `hoy-390x844-*`).
