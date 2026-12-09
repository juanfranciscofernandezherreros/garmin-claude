# Baseline previo a la retirada — spec 0095 (T002)

Medido sobre `origin/main` 4fda04c + los commits de documentación de la spec, **antes de tocar código**. Solo fixtures sintéticos: no se leyó `.env`, `.garmin_tokens`, `data/`, PostgreSQL ni Garmin.

## Contrato OpenAPI (`docs/openapi-v1.json`)

- SHA-256: `94610a67794ee2fca5eaaa1c81ebd069050916c9d5d8b1a3c68c0585b9eb862d`
- 16 rutas bajo `/api/v1/`: `bascula`, `bascula/{fecha}`, `comidas`, `comidas/{comida_id}`, `comparacion`, `dashboard`, `health`, `notas`, `notas/{nota_id}`, `peso`, `peso/{fecha}`, `plan`, `plan/{seccion}/{clave}`, `sync`, `vistas`.
- `comprobar.py contrato`: OK, 15 rutas v1 (las 16 de arriba cuentan `plan/{seccion}/{clave}` con dos métodos). El documento no debe cambiar al acabar la spec.

## `/api/v1/vistas` con datos inventados

`evidencias/hash_vistas.py` (desde la raíz, con `.venv`) calcula `vistas_service.componer` sobre las variantes `completa` y `escasa` de `backend/tests/integration/test_vistas.py` y da el SHA-256 de `{version, today, views}` ordenado. Claves de `views`: `actividad, agenda, agendaDias, articulos, calendarioComidas, carreras, coherencia, comidaHoy, forma, generado, hechas, hoy, kmSemanas, nutricion, peso, planPestana, resumen, salud, semanas, version` (`version` = 16).

| Variante | SHA-256 |
|---|---|
| completa | `9616b0d9a006aa55724807682a962715e9458299a7dbc4957abb4b38a7e6021e` |
| escasa | `2cbd2162764bb094625bbc5ee56775edcf48eb2ce5e2334631dce725393572f1` |

Los hashes dependen del día y de la hora de la máquina (las entradas inventadas son relativas a hoy y la variante `completa` lleva una sincronización «ahora»): valen para comparar dos códigos **en la misma sesión**. La primera medición de `completa` (hecha antes del primer commit) dio otro valor por ese motivo. Para T005 se calcularon con el script del commit base (`d147a06`, en una copia temporal) y con el código nuevo, en el mismo instante: **iguales** (`completa` 9616b0d9… y `escasa` 2cbd2162…). La versión del formato sigue siendo 16.

## `/api/v1/dashboard`, ETag y caché

- `version` = `"1"`, `generated_at` y capacidades `{notas, comidas, sincronizar}` en `dashboard_service`; sin cambios previstos.
- ETag, caché temporal e invalidación en el cliente: `frontend/tests/integration/api/etagCache.test.ts` y `errores.test.ts`; en el servidor, `backend/tests/contract/` y `backend/tests/integration/`.

## Pruebas

- `comprobar.py ci`: 17/18 obligatorias en OK. Único ERROR: `docs` (`docs/ingenieria-inversa.html` desalineado, conocido y señalado en el handoff; lo corrige T028).
- Backend (unitarias, integración con dobles, contratos): 211 pruebas, OK.
- `comprobar.py ci` marca `frontend` en OK sin navegador; el build React conectado, Vitest y Playwright se ejecutan en T031 con `npm ci` (no se habían instalado dependencias en esta copia).
