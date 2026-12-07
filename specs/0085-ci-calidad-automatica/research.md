# Investigación técnica — Spec 0085

## Inventario de comprobaciones (T001)

Todos los modos de `comprobar.py`, probados en un entorno de Python vacío (sin paquetes) para saber qué necesita cada uno:

| Entrada de la matriz | Modo o prueba | Requisitos | Decisión |
|---|---|---|---|
| `sintaxis-python` | `compile()` de cada `.py` de git, sin escribir `.pyc` | git | Obligatoria |
| `sintaxis-js` | `node --check` de cada `.js` de git | git, Node | Obligatoria |
| `specs` | `specs` (sin encadenar `reglas`, `docs` y `git`, que van aparte) | — | Obligatoria |
| `reglas` | `reglas` | — | Obligatoria |
| `docs` | `docs` (importa `notas_local.py`, solo biblioteca estándar) | git | Obligatoria |
| `git` | `git`, con la rama de la PR (`GITHUB_HEAD_REF`) si el checkout está suelto | git, hooks activos | Obligatoria |
| `comparar` | `comparar` | Node | Obligatoria |
| `entrenamientos` | `entrenamientos` (arnés con Garmin falso y red bloqueada) | módulo `garminconnect` | Obligatoria |
| `servidor` | `servidor` (`_ejecutar` falso, sin Garmin ni Supabase) | — | Obligatoria |
| `coherencia` | `coherencia ci/plan_ficticio.json` | Node, plan ficticio | Obligatoria |
| `transferencia` | `specs/0084-flujo-handoff/pruebas_transferencia.py` (clon temporal) | git | Obligatoria |
| `contrato-ci` | Matriz sintética: OK, ERROR, excepción, obligatoria sin requisito y opcional | — | Obligatoria |
| `dashboard` | `dashboard` | `dashboard.html`, que sale del plan de Supabase | Opcional, omitida |
| `plan` | `plan` | Supabase | Opcional, omitida |
| `navegador` | `navegador` | `dashboard.html` y Edge o Chrome | Opcional, omitida |
| `apk`, `android`, `connectiq` | sus modos | ficheros generados con los datos del usuario | Opcionales, omitidas |
| `transferencia` (modo) | valida un `handoff.md` concreto | un handoff | No es de la matriz: la cubre su batería de pruebas |

## Contrato de resultados (T003)

- Cada entrada termina en `OK`, `ERROR` u `OMITIDA`, con motivo en las dos últimas.
- `OMITIDA` sale de una opcional (siempre, con su motivo) o de una obligatoria a la que le falta un requisito (programa, módulo o fichero). Se comprueba **antes** de ejecutar: algunos modos (`comparar`, `coherencia`) salen con 0 y un aviso si no hay Node, y no pueden contar como superados.
- Una excepción o un código distinto de 0 es `ERROR`.
- `comprobar.py ci` sale con 0 solo si todas las obligatorias están en `OK`; si no, con 1.
- `COMPROBAR_CI_SIMULAR="fallo:<id>,omision:<id>"` fuerza un fallo o una omisión sin ejecutar esa entrada (para las pruebas negativas, como `COMPROBAR_NAVEGADOR` en la spec 0016).
- Con `GITHUB_STEP_SUMMARY` definido, añade allí la tabla en Markdown.
- Nombre estable del check: workflow `CI`, job `calidad obligatoria` → **`CI / calidad obligatoria`**.

## Decisiones

| ID | Decisión | Motivo |
|---|---|---|
| D001 | `comprobar.py ci` es la única entrada de la matriz | Evita duplicar lógica entre local y GitHub. |
| D002 | El workflow usa `pull_request` y `workflow_dispatch` | Cubre revisión automática y ejecución manual. |
| D003 | `permissions: contents: read` | El workflow no necesita publicar ni modificar el repositorio. |
| D004 | Fallar ante omisión obligatoria | Una prueba no ejecutada no cuenta como superada. |
| D005 | Repositorios temporales para pruebas Git | Impide modificar ramas, etiquetas o remotos reales. |
| D006 | Python 3.14 y Node 22 | Alineación con el entorno documentado y soporte actual del proyecto. |
| D007 | Se instala la biblioteca `garminconnect` (versión fijada) | `entrenamientos` construye los entrenamientos con sus clases. El arnés bloquea la red y sustituye `Garmin` por un falso: no hay cuenta, credenciales ni conexión. Sin ella la prueba sería una omisión obligatoria y el check siempre fallaría. |
| D008 | `coherencia` con un plan ficticio versionado (`ci/plan_ficticio.json`) | Sin Supabase no hay plan; el ficticio es inventado (fechas de 2099, objetivo y peso inventados) y sus semanas cuadran, así que una contradicción real en `ui/plan.js` sigue saltando. |
| D009 | `specs` no encadena `reglas`, `docs` ni `git` dentro de la matriz | Se ejecutan una vez cada una y su resultado se ve por separado. |
| D010 | `git` usa `GITHUB_HEAD_REF` cuando el checkout de la PR deja HEAD suelto | Sin rama local, todos los commits de la PR parecerían fuera de una rama de cambio. |

## Dependencias (T002)

- **Python 3.14** y **Node 22**, fijadas en el workflow con `actions/setup-python` y `actions/setup-node`. En Windows se usa el `.venv` del proyecto (Python 3.14) y el Node instalado.
- **`ci/requirements.txt`**: `garminconnect` y sus dependencias, con versiones exactas (las del `.venv`). No incluye `pg8000`: ninguna comprobación de la matriz abre Supabase.
- Sin `npm ci`: ninguna prueba de Node usa paquetes; `apk/package-lock.json` es de Cordova y no entra.
- `actions/checkout` con `fetch-depth: 0`: `git` necesita `origin/main` y las etiquetas, y `transferencia` clona la copia completa.

## Seguridad

El workflow no leerá `.env`, `.garmin_tokens` ni `data/` (están en `.gitignore`, así que no llegan al runner); no expondrá secretos ni los pide; no tendrá permisos de escritura; y las pruebas de Git usarán un directorio temporal sin remoto con escritura.
