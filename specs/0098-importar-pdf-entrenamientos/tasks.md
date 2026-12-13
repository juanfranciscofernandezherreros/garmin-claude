---
description: "Tareas para importar un PDF mensual de entrenamientos y publicar una sesión"
---

# Tareas: Importar PDF mensual y crear entrenamientos en Garmin

**Entrada**: documentos de diseño en `specs/0098-importar-pdf-entrenamientos/`.

**Requisitos previos**: spec aprobada, plan aprobado por el propietario, `research.md`, `data-model.md`, `contracts/api-importar-pdf.md` y `quickstart.md`.

**Pruebas**: por petición expresa del propietario, Claude ejecutará solo pruebas nuevas y focalizadas de la funcionalidad 0098, con PDFs inventados, Ollama simulado y Garmin simulado. No ejecutará las suites generales de backend/frontend, `comprobar.py ci` ni sincronización/login Garmin. La sección nueva se revisará en escritorio y 375 px y con axe; no se recorrerán ni probarán otras pestañas.

**Organización**: tareas agrupadas por historia. Marcar `[X]` solo tras ejecutar y verificar la tarea.

## Formato

- `[P]`: puede hacerse en paralelo, en otros ficheros y sin dependencia pendiente.
- `[US1]`/`[US2]`: historia a la que pertenece.
- Cada tarea cita los ficheros que implementa o prueba; los cambios de datos citan el campo canónico correspondiente en `data-model.md`.

---

## Fase 1: Preparación

**Objetivo**: incorporar la dependencia de extracción PDF sin tocar datos ni servicios reales.

- [X] T001 Añadir `pypdf==7.3.1` compatible con Python 3.14 a `backend/pyproject.toml` y resolver `backend/requirements.lock`; no instalar OCR ni dependencias IA cloud.

---

## Fase 2: Base compartida

**Objetivo**: dejar listos el almacenamiento local, aislamiento, límites y modelos usados por ambas historias.

- [X] T002 [P] Añadir las tablas de importación, sesión y publicación a `backend/db/schema.sql`, con claves, caducidad e índices para `Importacion.id`, `Importacion.user_id`, `Importacion.creada_en`, `Importacion.expira_en`, `Importacion.estado`, `SesionInterpretada.id`, `SesionInterpretada.importacion_id`, `SesionInterpretada.user_id`, `SesionInterpretada.posicion`, `SesionInterpretada.fecha`, `SesionInterpretada.deporte`, `SesionInterpretada.pagina_origen`, `SesionInterpretada.fila_calendario`, `SesionInterpretada.columna_dia`, `SesionInterpretada.nombre`, `SesionInterpretada.pasos`, `SesionInterpretada.evidencias`, `SesionInterpretada.avisos`, `SesionInterpretada.publicable`, `IntentoPublicacion.idempotency_key`, `IntentoPublicacion.user_id`, `IntentoPublicacion.sesion_id`, `IntentoPublicacion.estado`, `IntentoPublicacion.garmin_workout_id`, `IntentoPublicacion.fecha_programada`, `IntentoPublicacion.creado_en` y `IntentoPublicacion.actualizado_en` de `data-model.md`.
- [X] T003 Crear `backend/app/repositories/entrenamientos_pdf.py` con todas las consultas filtradas por `connection.usuario_actual()` para `Importacion.user_id`, `SesionInterpretada.user_id` e `IntentoPublicacion.user_id`, incluyendo lectura, escritura, limpieza acotada de filas caducadas solo del usuario actual y consulta idempotente.
- [X] T004 [P] Definir modelos cerrados y validadores Pydantic en `backend/app/schemas/entrenamientos_pdf.py` para sesiones, pasos Garmin compatibles, errores y estados de publicación conforme a `data-model.md` y `contracts/api-importar-pdf.md`.
- [X] T005 Ajustar `backend/app/main.py` y `backend/app/config/settings.py` para permitir hasta 10 MB solo en `POST /api/v1/entrenamientos-pdf/interpretar`, comprobar el límite declarado y real antes del parser, conservar 20 000 bytes en las demás rutas y permitir por CORS la cabecera `Idempotency-Key` sin debilitar las otras defensas.

**Punto de control**: límites por ruta, persistencia y modelos revisados; las historias pueden implementarse sin ampliar la superficie de otras rutas.

---

## Fase 3: Historia 1 — Leer el PDF mensual y elegir una sesión (Prioridad: P1, MVP)

**Objetivo**: leer el calendario mensual completo, relacionar sesiones con sus fechas, mostrar todas las sesiones y permitir seleccionar una sin publicar.

**Prueba independiente**: PDF sintético de calendario mensual con cabeceras `L M X J V S D`, entrenamiento en varias celdas, fechas de meses contiguos y bloques de texto fuera de orden; la app muestra sesiones y pasos con fecha correcta, resalta las series del miércoles sin seleccionar ni crear nada.

- [X] T006 [P] [US1] Crear `backend/tests/unit/test_importador_pdf_entrenamientos.py` con PDF sintético de una página que reproduzca la cuadrícula `L M X J V S D`, celdas vacías, sesiones, leyenda, días contiguos de otro mes y orden de extracción no cronológico; afirmar que la fecha sale de fila/columna y que miércoles es `X`, sin incluir el PDF real del club.
- [X] T007 [US1] Implementar extracción en `backend/app/services/importador_pdf_entrenamientos.py` con `pypdf` en modo `layout`, lectura de todas las páginas, rechazo de PDF inválido/cifrado/vacío y asociación explícita de bloque/celda a `SesionInterpretada.pagina_origen`, `SesionInterpretada.fila_calendario`, `SesionInterpretada.columna_dia` y `SesionInterpretada.fecha` de `data-model.md`; ante celda/fecha ambigua, no fabricar asociación publicable.
- [X] T008 [P] [US1] Crear `backend/app/integrations/ollama_local.py` para invocar JSON Schema a Ollama en loopback con tiempo límite, sin redirecciones externas, sin PDF binario y sin contenido de usuario en logs; validar extractos de evidencia literales de `SesionInterpretada.evidencias`.
- [X] T009 [US1] Completar `backend/app/services/importador_pdf_entrenamientos.py` para interpretar los bloques de calendario y persistir `Importacion.id`, `Importacion.user_id`, `Importacion.creada_en`, `Importacion.expira_en`, `Importacion.estado` y los campos de `SesionInterpretada` de `data-model.md`; no guardar PDF/texto íntegro ni llamar al cliente Garmin.
- [X] T010 [US1] Añadir `POST /api/v1/entrenamientos-pdf/interpretar` en `backend/app/api/v1/entrenamientos_pdf.py`, validación de usuario, errores seguros y router en `backend/app/api/router.py`; implementar el contrato binario de `contracts/api-importar-pdf.md` y regenerar `docs/openapi-v1.json`.
- [X] T011 [US1] Completar `backend/tests/unit/test_importador_pdf_entrenamientos.py` para PDF de varias páginas, calendario fuera de orden, fecha de borde de mes, caracteres mal extraídos, PDF dañado/cifrado/ilegible, más de 10 MB, texto ambiguo, Ollama ausente, JSON inválido y cero llamadas Garmin durante carga/selección/cancelación.
- [X] T012 [P] [US1] Añadir `backend/tests/contract/test_api_entrenamientos_pdf.py` para cabeceras locales, límite específico de 10 MB, límite global intacto, contrato OpenAPI y rechazo de importación/sesión de otro usuario al consultar `Importacion.user_id` y `SesionInterpretada.user_id` de `data-model.md`.
- [X] T013 [US1] Añadir modelos API tipados para `frontend/src/api/generated/schema.d.ts` desde `docs/openapi-v1.json` y cliente de llamadas en `frontend/src/features/entrenamientos/api.ts`, siguiendo `frontend/src/api/client.ts` y `contracts/api-importar-pdf.md`.
- [X] T014 [US1] Añadir la ruta y pestaña «Entrenamientos» en `frontend/src/app/tabs.ts` y `frontend/src/app/router.tsx`, con la página inicial en `frontend/src/features/entrenamientos/EntrenamientosPage.tsx` para carga, progreso, lista ordenada, filtro/selección individual y destaque visual de series de miércoles; el resaltado nunca selecciona automáticamente.
- [X] T015 [P] [US1] Añadir `frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx` para lista completa, fecha/pasos, selección única, destaque de miércoles, carga inválida y ausencia de llamada de publicación antes de confirmar.
- [X] T016 [US1] Añadir prueba Playwright focalizada en `frontend/tests/e2e/entrenamientos-pdf.spec.ts` para cargar PDF sintético y elegir las series de miércoles con backend/Ollama/Garmin simulados; no llamar servicios reales.

**Punto de control**: cargar, interpretar y seleccionar entrega la Historia 1; toda la colección del PDF permanece sin publicar.

---

## Fase 4: Historia 2 — Revisar y crear en Garmin la sesión elegida (Prioridad: P1)

**Objetivo**: permitir revisar/editar la única sesión seleccionada y publicarla solo con confirmación, conservando resultados parciales/ambiguos sin duplicar subidas.

**Prueba independiente**: con integración Garmin simulada, cancelar produce cero llamadas; confirmar crea y programa una sesión con la fecha elegida; doble confirmación no duplica; error parcial y timeout muestran su estado sin declarar éxito falso ni repetir subida.

- [X] T017 [P] [US2] Añadir pruebas focalizadas en `backend/tests/unit/test_publicacion_entrenamiento.py` para serialización Garmin, confirmación obligatoria, idempotencia, doble clic, upload y schedule simulados, éxito parcial y timeout ambiguo; todas las llamadas de red externas deben fallar si un test intenta usarlas.
- [X] T018 [US2] Implementar adaptador de publicación de carrera en `backend/app/integrations/garmin_client.py` o módulo acotado nuevo, apoyado en `garminconnect==0.3.20` y `garmin_auth`; convertir los pasos validados al formato Garmin y cubrir solo `upload_running_workout`/subida y programación, sin exponer tokens ni hacer push al reloj.
- [X] T019 [US2] Implementar caso de uso en `backend/app/services/publicacion_entrenamiento.py`: exigir confirmación, validar campos editados, reservar la acción y persistir `IntentoPublicacion.idempotency_key`, `IntentoPublicacion.user_id`, `IntentoPublicacion.sesion_id` y `IntentoPublicacion.estado` antes de llamar Garmin; persistir `IntentoPublicacion.garmin_workout_id`, `IntentoPublicacion.fecha_programada` y timestamps según `data-model.md`; ante resultado incierto no reintentar la subida.
- [X] T020 [US2] Añadir `POST /api/v1/entrenamientos-pdf/publicaciones` en `backend/app/api/v1/entrenamientos_pdf.py` con `Idempotency-Key`, cuerpo de confirmación y estados/error de `contracts/api-importar-pdf.md`; una clave repetida solo devuelve el resultado persistido.
- [X] T021 [US2] Completar `backend/tests/unit/test_publicacion_entrenamiento.py` y `backend/tests/contract/test_api_entrenamientos_pdf.py` para usuario ajeno, sesión expirada, petición cancelada/no confirmada, serialización de pasos, Garmin rechazado, timeout con resultado desconocido, éxito de subida con fallo de programación y reintento sin segunda subida.
- [X] T022 [US2] Completar `frontend/src/features/entrenamientos/EntrenamientosPage.tsx` con vista previa editable de nombre, fecha, deporte y pasos, botón de confirmación explícita, cancelar/regresar sin escritura, protección de doble clic y estados de `programado`, `creado_sin_programar`, `resultado_desconocido` y `fallido`.
- [X] T023 [US2] Completar `frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx` para edición, cancelar, confirmación explícita, doble clic, estado parcial/ambiguo/error y reintento de la misma clave sin repetir upload.
- [X] T024 [US2] Completar `frontend/tests/e2e/entrenamientos-pdf.spec.ts` con vista previa, edición, cancelar sin escritura, confirmar una sola sesión y errores de Garmin simulados; incluir aserción de una sola publicación.

**Punto de control**: solo la sesión revisada y confirmada llega a Garmin; las pruebas garantizan que no hay llamadas reales ni segunda subida automática.

---

## Fase 5: Registro y cierre

**Objetivo**: documentar el cambio, validar únicamente 0098 como pidió el propietario y dejar claros los límites de verificación.

- [X] T025 Actualizar `ARQUITECTURA.md`, `CHANGELOG.md` y `specs/README.md` con la pestaña, rutas, dependencias locales, almacenamiento temporal y restricciones de privacidad de 0098.
- [X] T026 Actualizar `docs/criterios.md` y `docs/fuente/historial.json` para `SC-001` a `SC-006`, regenerar `docs/ingenieria-inversa.html` solo mediante `python docs/generar.py` y reflejar los veredictos comprobados.
- [X] T027 Ejecutar solo los módulos nuevos backend de 0098, los tests Vitest de `EntrenamientosPage.test.tsx` y el Playwright focalizado de `entrenamientos-pdf.spec.ts`; registrar comandos y resultados reales. No ejecutar suites completas ni `comprobar.py ci`; si una dependencia segura no está disponible, marcar esa verificación pendiente.
- [X] T028 Revisar únicamente la nueva página en navegador local a escritorio y 375 px, correr axe focalizado, comprobar teclado/foco y consola; no sincronizar Garmin ni recorrer otras pestañas.
- [X] T029 Actualizar `spec.md` con veredictos SC-001–SC-006, cualquier limitación observada y el cierre; no marcar pruebas ni criterios sin evidencia.

---

## Dependencias y orden

- **Preparación (fase 1)**: independiente; resuelve la dependencia pypdf.
- **Base (fase 2)**: tras T001; T002 y T004 pueden avanzar en paralelo, T003 requiere T002, T005 es independiente de las tablas pero bloquea la carga API.
- **US1 (fase 3)**: tras base. T006 define primero el fixture sintético; T007 y T008 pueden avanzar en paralelo en distintos archivos; T009–T014 dependen de extracción/modelos/API según el componente; T015/T016 validan la historia completa.
- **US2 (fase 4)**: tras US1 y su sesión persistida. T017 define comportamiento del adaptador; T018/T022 pueden avanzar en paralelo en backend/frontend; T019–T021 cubren la API y sus estados; T023/T024 validan UI/API.
- **Registro y cierre**: después de US1 y US2.

## Oportunidades de paralelismo

- Fase base: T002 con T004; T005 en fichero independiente.
- US1: T007 con T008; T012 con T013 una vez fijado el contrato; T015 con el trabajo de API/UI si se respeta el mismo fichero sin ediciones simultáneas.
- US2: T017 y la UI T022 en archivos distintos; T023 una vez definida la interacción.

## Estrategia de entrega

1. **MVP**: completar US1 para el patrón de calendario mensual facilitado y su PDF sintético. Se puede cargar, ver todas las sesiones y elegir una; todavía no crea nada en Garmin.
2. **Publicación**: completar US2 tras revisar el mapeo de pasos Garmin y los estados de fallo/ambigüedad con dobles.
3. **Pruebas del propietario**: solo las pruebas focalizadas nuevas listadas en quickstart; no se afirma que la batería global haya pasado.
4. **Control humano**: el usuario aprueba `plan.md` antes de Claude y la confirmación de publicación Garmin sigue siendo obligatoria en la aplicación.

## Notas

- Los estados del plan se marcan `[X]` solo tras la verificación real por Claude.
- Commits por fase y fichero según `.claude/rules/git.md`; nada de `git add .`; no push, PR, merge ni etiqueta sin autorización específica.
- Ni el PDF del club ni un PDF real del propietario se guardan en Git o fixtures.

## Correcciones de la auditoría (2026-12-13)

- [X] T030 A-002: reintento idempotente de la programación (API, web y pruebas).
- [X] T031 A-003: una casilla de más de 2.000 caracteres se avisa y no se puede crear.
- [X] T032 A-004: aceptado por el propietario como limitación del respaldo con IA; sin cambios.
- [X] T033 A-006: sin duración estimada para distancias sin ritmo.
- [X] T034 A-001 y A-005: registro de la spec alineado y documentación regenerada.
- [X] T035 A-006: sin ningún tiempo en el PDF, la sesión se envía sin duración estimada.
