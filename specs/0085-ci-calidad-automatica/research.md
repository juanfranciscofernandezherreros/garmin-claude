# Investigación técnica — Spec 0085

## Inventario de comprobaciones

| Comprobación | CI Linux | Decisión |
|---|---:|---|
| Sintaxis Python/JavaScript | Sí | Obligatoria |
| `specs`, `reglas`, `docs` | Sí | Obligatoria |
| `comparar` | Sí, con Node | Obligatoria |
| `entrenamientos` | Sí, Garmin falso y red bloqueada | Obligatoria |
| `servidor` | Sí, servidor local y sin Garmin | Obligatoria |
| `transferencia` | Sí, repositorio temporal | Obligatoria |
| `coherencia` | Condicionada a datos locales | Obligatoria si el fixture está disponible; si no, fallo por omisión |
| navegador | No garantizada en Ubuntu | Omitida explícitamente con motivo |
| dashboard/Supabase | No | Omitida; no se usan credenciales |
| APK/Android/Connect IQ | No en el runner mínimo | Omitida; requiere toolchain específico |

## Decisiones

| ID | Decisión | Motivo |
|---|---|---|
| D001 | `comprobar.py ci` es la única entrada de la matriz | Evita duplicar lógica entre local y GitHub. |
| D002 | El workflow usa `pull_request` y `workflow_dispatch` | Cubre revisión automática y ejecución manual. |
| D003 | `permissions: contents: read` | El workflow no necesita publicar ni modificar el repositorio. |
| D004 | Fallar ante omisión obligatoria | Una prueba no ejecutada no cuenta como superada. |
| D005 | Repositorios temporales para pruebas Git | Impide modificar ramas, etiquetas o remotos reales. |
| D006 | Python 3.14 y Node 22 | Alineación con el entorno documentado y soporte actual del proyecto. |

## Dependencias

Se revisará la instalación de dependencias Python existente y se fijará solo el conjunto necesario para las pruebas. No se instalará Garmin Connect, Supabase ni toolchains móviles. `npm ci` solo se usará si una prueba Node requiere dependencias declaradas en `apk/package-lock.json`; de lo contrario se usará el Node del runner.

## Seguridad

El workflow no leerá `.env`, `.garmin_tokens` ni `data/`; no expondrá secretos; no tendrá permisos de escritura; y las pruebas de Git usarán un directorio temporal sin remoto con escritura.
