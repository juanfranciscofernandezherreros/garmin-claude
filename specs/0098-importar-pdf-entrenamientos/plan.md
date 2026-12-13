# Plan de implementación: Importar PDF mensual y crear entrenamientos en Garmin

**Carpeta**: `specs/0098-importar-pdf-entrenamientos/` | **Fecha**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Estado del plan**: aprobado por el propietario el 2026-12-13, junto con las tareas, con retención de 24 horas para importaciones y sesiones y de 180 días para el estado de publicación (registrado en `spec.md`).

**Entrada**: especificación aprobada `specs/0098-importar-pdf-entrenamientos/spec.md`.

## Resumen

Añadir una sección React para cargar un PDF mensual de hasta 10 MB, extraer el texto y su disposición en página de todas sus páginas con `pypdf`, y obtener sesiones estructuradas mediante Ollama en loopback. La persona elige y revisa una sesión; solo su confirmación explícita inicia las escrituras Garmin. El PDF y los borradores permanecen en el ordenador, con caducidad; los estados de publicación se guardan para evitar duplicados y recuperar resultados ambiguos sin repetir la carga.

## Contexto técnico

**Lenguaje/versión**: Python 3.14 en `.venv`; React 19 y TypeScript.

**Dependencias principales**: FastAPI, Pydantic, `pg8000`, `garminconnect==0.3.20`, `pypdf==7.3.1`; actualizar `backend/requirements.lock`. Para Ollama se usará `urllib` de la biblioteca estándar, sin cliente remoto ni dependencia de otro proveedor.

**IA local**: Ollama HTTP solo en `127.0.0.1`; modelo inicial `qwen3.5:4b` (ya instalado en esta máquina). No se descargará el modelo desde la aplicación ni se enviarán texto o PDF a Internet. Si Ollama o el modelo no están disponibles, se devuelve un error local comprensible y no hay alternativa remota.

**Almacenamiento**: PostgreSQL local, esquema `garmin`, para importaciones interpretadas con caducidad y estados de publicación. No se guarda el PDF ni el texto completo extraído. Las tablas nuevas incluyen `user_id`; todas las lecturas y escrituras filtran por `connection.usuario_actual()`.

**API y seguridad**: router nuevo bajo `/api/v1/`, con las defensas locales existentes (`Host`, `Origin`, `X-Notas`, `Cache-Control: no-store`). La API aceptará PDF binario y aplicará el límite de 10 MB (10 000 000 bytes) en esta ruta sin ampliar el límite general actual de 20 000 bytes. El límite se aplicará antes de procesar el cuerpo y también durante su lectura. Se actualizará la lista CORS de cabeceras permitidas para que el navegador envíe `Idempotency-Key`; el resto de defensas no se relaja.

**Interfaz**: añadir la pestaña «Entrenamientos» a `frontend/src/app/tabs.ts` y `frontend/src/app/router.tsx`; mantener la regla de que React solo presenta datos y llama a FastAPI.

**Pruebas**: solo pruebas focalizadas nuevas de 0098 con PDF sintético, Ollama simulado y Garmin simulado. No se ejecutarán las baterías generales backend/frontend ni `comprobar.py ci`. Para la página nueva se hará comprobación focalizada en escritorio y 375 px y axe, sin recorrer o probar el resto de secciones.

**Plataforma**: Windows 11; servicio API local `127.0.0.1:5182`; frontend `127.0.0.1:5180`.

**Tipo**: panel local personal de entrenamiento, web React conectada a FastAPI y PostgreSQL.

**Objetivos de rendimiento**: procesar el PDF de un mes con espera visible y estado de carga; límites de tiempo configurables para el extractor IA y operaciones Garmin; no se promete latencia fija porque dependen del equipo y de Garmin.

**Restricciones**: no se escribe en Garmin al cargar, interpretar, seleccionar, editar o cancelar; no se publica sin confirmación; no hay envío automático al reloj; no se persiste el archivo original; IA y datos solo locales; tokens exclusivamente en el backend.

**Alcance**: API, servicios, esquemas, repositorio y tablas locales; pestaña React, contratos OpenAPI y pruebas nuevas focalizadas. Sin OCR, publicación masiva ni envío al reloj.

## Comprobación de la constitución

| Principio | Resultado | Aplicación |
|---|---|---|
| I. La media maratón manda | Cumple | Facilita cargar sesiones del plan; no cambia distancias, ritmos ni el plan aprobado. |
| II. Privacidad de datos de salud | Cumple | PDF, borradores y resultados solo en este ordenador; sin logs de contenido ni servicios externos; filtro por usuario en tablas nuevas. |
| III. Decide el usuario | Cumple | Publicar requiere confirmación explícita; hay aprobación de spec y la del plan queda pendiente; no se publica ni sincroniza al abrir la sección. |
| IV. En español | Cumple | Etiquetas, errores, documentos y commits en español; nombres del código existentes se conservan. |
| V. Un solo sitio para cada dato | Cumple | No se cambia el plan; la fecha del PDF es propuesta editable para programar el entrenamiento en Garmin. |
| VI. Una interfaz conectada | Cumple | Una sección React usa únicamente la API local; el backend conserva las únicas integraciones con PostgreSQL, Ollama y Garmin. |
| VII. Verificado y documentado | Cumple con alcance focalizado | Tests nuevos de la funcionalidad, API tipada, axe y revisión de la página en escritorio/375 px. Por instrucción expresa registrada en la spec no se ejecutará la batería general ni CI; el cierre informará solo lo ejecutado. |
| VIII. Control de versiones con Git | Cumple | Rama `feature/0098-importar-pdf-entrenamientos`, commits de fase por fichero, hooks activos y sin push/merge/etiqueta. |
| IX. Colaboración entre agentes | Cumple | Codex planifica y analiza; Claude implementará y probará una vez aprobados spec y plan. |

**Puerta antes de fase 0**: sin incumplimientos detectados en el diseño propuesto. La aprobación del plan queda pendiente del propietario antes de generar autorización para implementar.

## Fases de diseño

### Fase 0 — Investigación

- Confirmar extracción de texto multipágina y modo de disposición de página sin OCR con `pypdf` y soporte de Python 3.14.
- Confirmar salida estructurada JSON Schema de Ollama local y ausencia de fallback de red.
- Confirmar la compatibilidad de `garminconnect==0.3.20` para subir un entrenamiento de carrera y programarlo, con cliente y autenticación exclusivos del backend.
- Resolver el límite de 20 000 bytes del middleware actual para permitir como máximo 10 000 000 bytes en la ruta de PDF, manteniendo el límite global para el resto.
- Revisar la entrega parcial Garmin: subir y programar son dos llamadas no atómicas; guardar estados y no repetir una subida cuando el resultado sea incierto.

### Fase 1 — Diseño

- `data-model.md`: importación temporal, sesiones interpretadas y publicación idempotente; tablas nuevas por usuario y caducidad; nunca PDF ni texto íntegro.
- `contracts/api-importar-pdf.md`: carga binaria, resultado de interpretación y confirmación idempotente de una sesión.
- `quickstart.md`: ejecución de escenarios funcionales con dependencias simuladas y comprobación manual focalizada de interfaz.
- La extracción recorre todas las páginas y conserva el orden y las coordenadas/disposición de sus bloques. El modelo del PDF de ejemplo es una hoja mensual tipo calendario: cabecera con días `L M X J V S D`, filas semanales y cada entrenamiento colocado en la celda de su fecha; incluye días contiguos del mes anterior/siguiente. La letra `X` identifica miércoles. La extracción plana separa bloques de entrenamiento de la cuadrícula de fechas; por tanto, el sistema debe reconstruir la relación fila/columna/fecha con disposición y no asignar fechas por orden de texto.
- La IA devuelve estructura y extractos de evidencia; el backend valida referencias contra el texto extraído y mantiene el vínculo con la celda/fecha. Los campos inciertos llevan advertencias, no valores inventados. Si no se puede asociar una sesión de forma inequívoca a una fecha, se muestra sin proponer una publicación válida.
- No se añade límite de páginas; el límite de entrada aprobado por spec es 10 MB (10 000 000 bytes). El lector informa errores del archivo y no lo conserva.
- `POST /interpretar` guarda solo la interpretación estructurada temporal, con fecha de expiración; la carga se lee desde memoria limitada y el archivo se libera al terminar.
- `POST /publicar` exige `Idempotency-Key` único por usuario y confirmación; registra `en_progreso` antes de llamar a Garmin. Estados: `programado`, `creado_sin_programar`, `resultado_desconocido` o `fallido`. Si falla la programación tras subir, se permite reintentar solo la programación del mismo ID, nunca volver a subir automáticamente. Si no se sabe si Garmin creó el entrenamiento, no se reintenta y se muestra resultado incierto.
- La IA local recibe texto extraído, nunca bytes PDF. Todas las llamadas tienen destino loopback y tiempo límite; el prompt prohíbe completar campos sin evidencia. Se valida el JSON y la estructura contra el dominio de entrenamientos Garmin antes de ofrecer publicar.

### Puerta de constitución después de fase 1

| Principio | Resultado tras diseño |
|---|---|
| I | Cumple; no se modifica el plan deportivo. |
| II | Cumple; datos locales, consultas SQL acotadas a `usuario_actual()`, caducidad de borradores y sin logging sensible. |
| III | Cumple; solo la acción confirmada llama al adaptador Garmin. La aprobación del plan sigue siendo requisito previo. |
| IV | Cumple; artefactos y textos visibles en español. |
| V | Cumple; la sesión se propone en Garmin, no se altera `garmin.plan`. |
| VI | Cumple; React → API local; Ollama y Garmin quedan en backend. |
| VII | Cumple con verificación focalizada nueva acordada en spec: pruebas sintéticas por historia, axe y revisión visual de la sección. Baterías globales quedan expresamente fuera de alcance. |
| VIII | Cumple; fase documental committeada en rama aprobada; sin push ni integración. |
| IX | Cumple; implementación corresponde a Claude tras aprobación del plan. |

## Estructura prevista

```text
backend/app/api/v1/entrenamientos_pdf.py
backend/app/schemas/entrenamientos_pdf.py
backend/app/services/importador_pdf_entrenamientos.py
backend/app/services/publicacion_entrenamiento.py
backend/app/repositories/entrenamientos_pdf.py
backend/app/integrations/ollama_local.py
backend/app/integrations/garmin_client.py              # adaptación limitada y simulable
backend/db/schema.sql                                   # tablas user_id y limpieza por caducidad
backend/tests/unit/test_importador_pdf_entrenamientos.py
backend/tests/unit/test_publicacion_entrenamiento.py
backend/tests/contract/test_api_entrenamientos_pdf.py
frontend/src/app/tabs.ts
frontend/src/app/router.tsx
frontend/src/features/entrenamientos/EntrenamientosPage.tsx
frontend/src/features/entrenamientos/api.ts
frontend/tests/features/entrenamientos/               # pruebas nuevas de UI
docs/openapi-v1.json
specs/0098-importar-pdf-entrenamientos/
```

**Decisión de estructura**: mantener extracción/parsing, sesión Garmin y persistencia en capas separadas. La UI no conoce Garmin ni PostgreSQL. Las publicaciones usan almacenamiento local para evitar dobles envíos incluso después de que la vista se vuelva a cargar; no se guardan bytes ni texto íntegro del PDF.

## Riesgos y límites

- Ollama y el modelo local pueden no estar instalados o iniciados en otro equipo; la aplicación debe explicar el requisito, no descargar modelos ni recurrir a un proveedor remoto.
- Las respuestas de Garmin no permiten transacción atómica entre subida y programación. Los estados persistidos deben conservar explícitamente éxito parcial o resultado desconocido y evitar reintentos de subida.
- Las retenciones propuestas son 24 horas para importación/sesiones y 180 días para el estado mínimo de publicación; el propietario debe aprobar esos plazos junto con el plan.
- El formato visual de PDFs del club puede variar por sede/mes. La batería sintética debe incluir el patrón calendario del PDF público de Villalba y un caso con orden de extracción alterado; no se versiona el PDF descargado ni se copian sus sesiones reales a los fixtures.
- La cobertura focalizada no demuestra que la suite general esté verde. El informe de cierre debe decirlo.

## Seguimiento de complejidad

| Excepción/protección adicional | Justificación | Alternativa más simple descartada |
|---|---|---|
| Tablas temporales con caducidad e idempotencia persistente | Permiten reabrir el resultado y no duplicar acciones tras doble clic o recarga; cumplen propiedad/aislamiento y retienen solo los datos mínimos locales. | Mantenerlo solo en memoria perdería el resultado al reiniciar el servidor y podría repetir una escritura. |
| Excepción de tamaño exclusiva en ruta de PDF | La API actual limita todos los cuerpos a 20 000 bytes y la spec acepta PDF de hasta 10 MB. | Elevar el límite global ampliaría innecesariamente la superficie de todas las rutas. |
