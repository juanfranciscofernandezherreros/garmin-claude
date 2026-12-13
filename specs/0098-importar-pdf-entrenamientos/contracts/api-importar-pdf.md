# Contrato HTTP: importar PDF y publicar una sesión

Base: `/api/v1`. Todas las rutas mantienen las defensas locales actuales: host loopback, `X-Notas: 1`, `Origin` permitido si se envía, y `Cache-Control: no-store`. El usuario se determina en el backend. La interfaz nunca conoce credenciales Garmin.

## `POST /entrenamientos-pdf/interpretar`

Carga un único PDF mensual como cuerpo `application/pdf` (no multipart, no Base64). Límite inclusivo de 10 MB (10 000 000 bytes). El endpoint rechaza longitud ausente/inválida, cuerpo mayor, firma PDF incorrecta, cifrado, corrupción y texto ausente. El tamaño se vuelve a limitar mientras se lee.

El backend extrae todas las páginas en orden y modo de disposición (filas, columnas y bloques ubicados), llama a Ollama en loopback y valida la respuesta estructurada. En el patrón del ejemplo, las columnas de calendario son `L M X J V S D`, con miércoles en `X`; la sesión debe conservar el vínculo a su celda y fecha, incluidos días vecinos de otro mes. No se asigna una sesión a una fecha por el orden plano de extracción. No llama a Garmin. El PDF binario y texto integral se liberan al finalizar; persiste únicamente el modelo estructurado temporal y extractos de evidencia.

Respuesta `200`:

```json
{
  "importacionId": "uuid-opaco",
  "expiraEn": "2026-12-12T18:00:00Z",
  "sesiones": [
    {
      "id": "uuid-opaco",
      "fecha": "2026-12-16",
      "deporte": "carrera",
      "nombre": "Series",
      "pasos": [],
      "avisos": [],
      "publicable": true,
      "destacada": true
    }
  ]
}
```

`destacada` es solo una sugerencia de interfaz para series del miércoles; no selecciona ni publica una sesión. El contrato no devuelve texto PDF, evidencia completa ni credenciales.

Errores comunes: `400` PDF no válido/no legible o calendario ambiguo, `413` supera límite, `422` sin sesiones estructurables, `503` Ollama/modelo local no disponible o timeout. Respuesta `ApiError` sin cuerpo del PDF ni detalle del modelo.

## `POST /entrenamientos-pdf/publicaciones`

Confirma una sola sesión. Requiere cabecera `Idempotency-Key` UUID y cuerpo. La respuesta CORS preflight de la ruta permitirá esa cabecera junto con `X-Notas` y `Content-Type`; no se abre el origen a otros hosts:

```json
{
  "importacionId": "uuid-opaco",
  "sesionId": "uuid-opaco",
  "confirmada": true,
  "entrenamiento": {
    "nombre": "Series revisadas",
    "fecha": "2026-12-16",
    "deporte": "carrera",
    "pasos": []
  }
}
```

La API comprueba que la importación y sesión pertenecen al usuario actual y no han caducado; valida de nuevo los campos editados; persiste `en_progreso` e invoca Garmin únicamente después de `confirmada: true`. `confirmada: false`, campo ausente, sesión ajena/expirada o pasos incompatibles no producen escritura Garmin.

Respuesta `200` para una acción aceptada o repetida:

```json
{
  "idempotencyKey": "uuid",
  "estado": "programado | creado_sin_programar | resultado_desconocido | fallido",
  "fechaProgramada": "2026-12-16",
  "mensaje": "Resultado de la publicación"
}
```

La repetición de la misma clave devuelve el estado persistido y nunca inicia una segunda subida. Ante timeout o resultado incierto, el servidor conserva `resultado_desconocido`; no reintenta. Si Garmin confirmó la subida pero la programación falló, se informa `creado_sin_programar` y se conserva el ID para soporte/manualidad; no se sube otra copia.

Errores: `400` confirmación inválida, `404` recurso inexistente o de otro usuario, `409` clave ya asociada a otra sesión/acción concurrente, `422` esquema o entrenamiento incompatible, `503` servicio local/dependencia no disponible. Mensajes nunca incluyen token, texto PDF, respuesta Garmin íntegra ni identificador personal.

## `POST /entrenamientos-pdf/publicaciones/{idempotencyKey}/programar`

Sin cuerpo. Reintenta solo la programación de una publicación `creado_sin_programar`, con el identificador y la fecha guardados; nunca sube. Responde como `publicaciones`. Ya `programado`: lo devuelve sin llamar a Garmin. 404 si la clave no consta; 409 si está en curso o no hay nada que programar. Si vuelve a fallar, queda `creado_sin_programar`.

## Esquema OpenAPI

Actualizar `docs/openapi-v1.json` desde el OpenAPI de FastAPI. `application/pdf` se documenta como `type: string, format: binary`; la llamada de publicación como JSON con modelos Pydantic cerrados a campos desconocidos. Regenerar `frontend/src/api/generated/schema.d.ts` desde ese documento mediante el script existente; la interfaz usa la API tipada.
