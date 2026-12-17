# US2 · Panel vacío, aislamiento y borrador del plan (T026–T035)

2026-12-17 · Claude Code · Linux, Python 3.14 y PostgreSQL 16 desechable, Node 22, Chrome del sistema. Solo datos
inventados; sin base real, AWS ni Garmin.

| Prueba | Resultado |
|---|---|
| `backend/tests/integration/test_aislamiento_multiusuario.py` (API de Lambda + contrato v2 + base con RLS; cuentas P, A y B) | 9 OK |
| `backend/tests/contract/test_multiusuario.py` | 3 OK |
| Puerta `pruebas_aislamiento.py` (todas las de integración 0106) | OK, sin omitidas |
| Batería completa del backend | Los mismos fallos que había antes de empezar; ninguno nuevo (las mediciones web de `tests/performance/auditoria/test_web` piden Edge y su compilación: en esta máquina no terminan) |
| `npx vitest run` en `frontend/` | 126 OK; 1 fallo que ya estaba (`fuentes.test.ts` espera `credentials: 'omit'` y el cliente usa `same-origin` desde 0103) |
| `npx playwright test` (panel, con `PLAYWRIGHT_CHANNEL=chrome`) | 60 OK, incluido `multiusuario.spec.ts` a 1280 y 375 px |
| `comprobar.py contrato` y `topologia` | OK |

## Cobertura

- Por cuenta: notas, peso, báscula, comidas y seguimiento; recurso ajeno e inexistente dan la misma respuesta (404,
  mismo código); misma fecha en dos cuentas independiente; usuario en el cuerpo → 422 y en la consulta se ignora; rol
  falso, identidad inexistente o cuenta suspendida → 403 antes de la API.
- Cuenta nueva: `/dashboard` con `data: []`, `details: {}`, `plan: null`, `estado_datos: sin_datos`,
  `estado_plan: ausente` y capacidades sin Garmin; `/vistas` con `views: null`; `/plan` → 404 `sin_plan`; ficha y
  comparación → 404; listas vacías. La actividad de otra cuenta no existe para esta.
- Caché del backend por cuenta (como mucho 16, caducidad 15 min) y ETag propio: el de A no da 304 a B. La lectura
  incremental de actividades y diario también por cuenta y acotada.
- Borrador: propio, versión obligatoria (409 si cambió), invisible para otra cuenta, publicación solo con
  `confirmar: true` y rechazada sin escribir nada si el plan está incompleto. No escribe en Garmin.
- `GET/PATCH /cuenta` y `PUT /cuenta/privacidad`: sin sujeto, correo, rol ni `user_id`; el BFF añade un
  `ambito_sesion` opaco por sesión.
- Web: en las diez pestañas que pintan vistas, una cuenta nueva ve «Crea tu planificación», el aviso de Garmin no
  disponible y el editor del borrador; ninguna cifra, consejo ni plan ajeno; sin botón de sincronizar; axe sin
  violaciones; 375 px sin scroll horizontal. Al recibir un 401 o al pulsar «Salir» se cancelan y vacían las consultas
  y se recarga la entrada: nada de la sesión anterior queda en memoria; solo el tema en `localStorage`.

## Limitaciones

- Con datos parciales (actividades sin plan, o plan sin actividades) no se calculan vistas parciales: se enseña el
  panel vacío con el estado. Las cuentas ordinarias no tienen integración con Garmin (0106/P1), así que no tendrán
  actividades; el caso parcial solo afectaría al propietario si borrara su plan.
- En una cuenta nueva, Peso y Seguimiento dependen de las vistas y muestran el panel vacío; Notas sí funciona.
- El editor del borrador escribe cada entrada en JSON: es explícito pero poco amable. Una ayuda guiada queda fuera.
