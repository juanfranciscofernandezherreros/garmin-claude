# Investigación — Importar PDF mensual y crear entrenamientos

**Fecha**: 2026-12-12
**Alcance**: decisiones técnicas para `spec.md`; no se ha conectado con Garmin.

## PDF: extracción local

**Decisión**: usar `pypdf` desde Python, pasando bytes del PDF validado en memoria. Recorrer páginas en orden y usar `PageObject.extract_text(extraction_mode="layout")` para conservar posición relativa de bloques. PDF escaneado, cifrado, dañado, vacío o sin texto suficiente se informa como no compatible; OCR queda fuera del MVP.

**Rationale**: no hay dependencia PDF en `backend/pyproject.toml`; pypdf permite extracción por página y dispone de modo de disposición. El flujo no necesita guardar una ruta o archivo temporal.

**Alternativas**: OCR/renderizado se descarta porque está fuera de spec y ampliaría datos y dependencias; enviar el PDF a una API remota contradice la decisión de privacidad; implementar un parser PDF propio no es apropiado.

Fuentes técnicas: [documentación de extracción de texto de pypdf](https://pypdf.readthedocs.io/en/latest/user/extract-text.html), [clasificadores y requisito de Python de pypdf en PyPI](https://pypi.org/project/pypdf/).

## Formato del documento de ejemplo

Se descargó en una carpeta temporal el PDF público facilitado por el usuario: [VILLALBA, diciembre 2026](https://www.clubcorredores.com/Entrenamientos_2026-2027/Diciembre/VILLALBA.pdf). El archivo es una sola página, de 113,9 KB, no cifrada y con texto extraíble. No se añade el PDF al repositorio ni se copian sesiones reales a documentación o fixtures.

La extracción de texto por defecto produce bloques de sesiones separados de la cuadrícula mensual y de las fechas; por ese resultado plano no se puede asumir qué entrenamiento corresponde a qué día. `extract_text(extraction_mode="layout")` sí conserva en este archivo las columnas `L M X J V S D`, las filas semanales y los bloques colocados bajo cada día. `X` identifica miércoles. En los extremos aparecen fechas del mes anterior/siguiente y la leyenda inferior contiene texto que no es sesión diaria. Algunos caracteres acentuados pueden extraerse con reemplazos; las palabras ambiguas deben señalarse para revisión.

**Decisión revisada**: usar la salida de disposición como entrada principal del análisis. La IA procesa el bloque situado en una celda y lo devuelve vinculado a la fecha derivada de la cabecera mes/año, fila y columna. El backend valida que los extractos existan en ese bloque y que la fecha calculada sea válida. Sin correspondencia inequívoca, no se propone una sesión publicable. Las pruebas usarán PDF sintético de calendario mensual con `L M X J V S D`, varios bloques, días de mes vecino y orden de extracción no coincidente con orden cronológico.

## Interpretación IA local

**Decisión**: invocar API HTTP de Ollama en loopback con salida restringida por JSON Schema. Usar `qwen3.5:4b` como modelo inicial configurado localmente; no descargarlo desde el producto ni cambiar a un proveedor remoto si Ollama falla. Validar fechas, pasos, unidades, avisos y extractos de evidencia en backend.

**Rationale**: el endpoint de Ollama documenta `format` mediante JSON Schema para respuestas estructuradas y el catálogo publica la etiqueta `qwen3.5:4b`. En esta máquina ya está disponible el modelo indicado. El endpoint permanece local; el transporte se implementa con `urllib` estándar, sin cliente remoto ni dependencia adicional.

**Alternativas**: servicio de IA cloud rechazado por FR-010; JSON libre rechazado por validación insuficiente; reglas deterministas solas no bastan para formatos mensuales variables. La IA propone estructura, pero no sustituye la revisión explícita.

**Controles**: destino loopback, sin seguir redirecciones a hosts externos; tiempo límite; no incluir nombres, texto PDF ni respuestas en logs; no enviar bytes PDF; error local visible si servicio/modelo no disponible. El backend valida que cada extracto citado aparezca en el bloque de calendario asociado; la persona confirma y puede corregir antes de crear.

Fuentes: [salidas estructuradas de Ollama](https://ollama.com/blog/structured-outputs), [catálogo Ollama `qwen3.5:4b`](https://ollama.com/library/qwen3.5%3A4b).

## Garmin: publicar y programar

**Decisión**: encapsular llamadas existentes de `garminconnect==0.3.20` en integración backend, usando exclusivamente tokens gestionados por `garmin_auth`. Enviar solo la sesión confirmada; nunca llamar Garmin desde la vista ni durante interpretación.

**Rationale**: la dependencia ya está fijada por el proyecto y el paquete instalado expone operaciones de subida y programación de entrenamientos de carrera. Es una integración no oficial; las pruebas reemplazan el cliente por un doble.

La referencia de `python-garminconnect` describe `upload_running_workout(workout)` y `schedule_workout(workout_id, date_str)`, y el formato de entrenamiento organiza `sportType`, `workoutSegments` y `workoutSteps`. La versión del repo está fijada en `0.3.20`; Claude debe construir el payload para esa versión y no copiar datos de una cuenta real. Fuentes: [documentación PyPI de garminconnect](https://pypi.org/project/garminconnect/), [referencia de métodos del repositorio](https://github.com/cyberjunky/python-garminconnect/blob/master/README.md), [modelo de entrenamiento](https://github.com/cyberjunky/python-garminconnect/blob/master/garminconnect/workout.py).

**Límite de consistencia**: subir y programar son operaciones externas independientes. Persistir `en_progreso` antes de llamar y guardar el identificador de Garmin inmediatamente tras respuesta válida. Si programar falla, preservar `creado_sin_programar`; una posible repetición solo programa ese ID. Ante timeout/error ambiguo de subida, preservar `resultado_desconocido` y no repetir automáticamente.

## API local y tamaño de petición

**Decisión**: endpoint FastAPI con cuerpo binario `application/pdf`; no se requiere `python-multipart`. La entrada de PDF tiene límite propio inclusivo de 10 MB (10 000 000 bytes), control de `Content-Length` y contador durante la lectura. El resto de rutas sigue en 20 000 bytes. Contrato OpenAPI declara el binario.

**Rationale**: `backend/app/main.py` comprueba globalmente el tamaño de cuerpo y `backend/app/config/settings.py` fija actualmente 20 000 bytes. Un PDF aprobado de hasta 10 MB necesita una excepción limitada a su endpoint. Mandar el objeto File como cuerpo binario desde React evita Base64 y dependencia multipart.

**Alternativas**: aumentar el límite global ampliaría todas las rutas; Base64 aumenta el tamaño; multipart requiere dependencia y manejo de su sobrecarga.

## Persistencia y protección contra duplicados

**Decisión**: PostgreSQL local conserva importación estructurada y estados de publicación con caducidad; nunca el original ni texto íntegro. Las filas nuevas incluyen `user_id`, usan `connection.usuario_actual()` y todas las operaciones filtran por usuario. El borrado por caducidad elimina detalles de borrador; los estados mínimos de publicación se retienen para idempotencia según `data-model.md`.

**Rationale**: estado solo en memoria se pierde al reiniciar el servidor, contradiciendo la detección de doble acción y dificultando recuperar resultado. Persistir solo estructura validada local mantiene el PDF efímero.

## Decisiones para implementación

- Incorporar `pypdf==7.3.1` al proyecto y lock; esa versión es compatible con Python 3.14.
- Ollama y `qwen3.5:4b` no se instalan ni descargan automáticamente. Documentar el requisito y el error cuando falte.
- El máximo de entrada sigue siendo el fijado en la spec: 10 MB (10 000 000 bytes); no se añade límite adicional de páginas.
- Probar calendario sintético que reproduzca la cuadrícula (incluida la X de miércoles) y cada escenario con dobles. No guardar en Git el PDF público descargado ni copiar sus entrenamientos a fixtures.
- Verificar Garmin solo con mock; no iniciar sesión ni hacer escrituras reales.
