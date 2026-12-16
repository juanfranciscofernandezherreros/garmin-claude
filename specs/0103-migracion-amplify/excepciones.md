# Excepciones de equivalencia de 0103

La spec exige que la API TypeScript dé los mismos resultados, errores y efectos que FastAPI y que cualquier
excepción se registre aparte y se apruebe. Aquí van las diferencias que se han decidido **no** igualar, con su
motivo. Las demás diferencias encontradas se corrigen en el código y se prueban.

| ID | Diferencia | Dónde | Motivo | Estado |
|---|---|---|---|---|
| E1 | Python (`date.fromisoformat`, 3.11+) también admite fechas ISO compactas o por semana (`20261215`, `2026-W50-2`) y las guarda como `AAAA-MM-DD`; TypeScript solo admite `AAAA-MM-DD` y responde 400 «La fecha no es válida.» | Notas, comidas, peso (y las rutas con fecha que se porten) | La web siempre envía `AAAA-MM-DD`; las otras formas son un efecto no buscado de Python. Igualarlas complica la validación sin beneficio | propuesta, pendiente de aprobación |
| E2 | En un 422, FastAPI rellena `field_errors` con el mensaje de Pydantic de cada campo; TypeScript devuelve `field_errors: null` | Todas las rutas | Los mensajes de Pydantic están en inglés y dependen de su versión; la web solo enseña `message` | propuesta, pendiente de aprobación |
| E3 | Un número decimal sin parte fraccionaria se serializa `72.0` en Python y `72` en JavaScript | Peso, báscula y cualquier campo `float` | Mismo valor numérico en JSON; la web lo lee igual | propuesta, pendiente de aprobación |
| E4 | En la nube, plan en Garmin (31) y publicar o programar (34, 35) responden 503 «Solo desde el PC»; en el PC funcionan igual que hoy. Sincronizar (13) sale de E4 con D5 e interpretar PDF (32) con D6 (OpenAI en la nube) | Esas tres operaciones | Decisión D1 = A (15/12/2026): Garmin y Ollama solo desde el PC; D5 (16/12/2026) | aprobada con D1 (15/12/2026); modificada con D5 y D6 (16/12/2026) |

## Diferencias encontradas y corregidas (T002)

- `pg` devolvía los `BIGINT` (los `id`) como texto: se convierten a entero en `app/api/v1/[...path]/route.js`.
- `round(x, 1)` de Python desempata al par (72,25 → 72,2) y `toFixed` hacia arriba: `redondear1` en
  `backend-node/python.mts`.
- `str.strip()` de Python y `String.trim()` no quitan los mismos caracteres: `quitarEspacios` en
  `backend-node/python.mts`.
- En el peso, FastAPI valida el cuerpo (422) antes que la fecha (400); en notas y comidas, el `id` fuera de rango
  da 422 antes de mirar el cuerpo.
- Los errores llevan siempre `request_id` y `field_errors`, como `ApiError`.
