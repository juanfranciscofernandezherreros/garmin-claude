# Informe de auditoría 0088

- **Spec**: 0088-base-datos-local
- **Commit auditado**: e644a17620c3fa188cdc84560145319a73e651da
- **Commit anterior**: c1538d8e498d8e4f2e11305c586bbc7de01909a9 (commit de implementación declarado por el handoff)
- **Auditor**: Codex
- **Estado**: bloqueada
- **Riesgo**: crítico
- **Justificación del riesgo**: cambia el destino de lectura y escritura de datos de Garmin y del plan, incluyendo la sincronización.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: `comprobar.py ci` ejecutado localmente: 13/14 comprobaciones obligatorias superadas; `git` falla por los 9 commits con ámbito 0087, `core.hooksPath` absoluto y merge `dddbed9` sin etiqueta. La comprobación `conexion` pasa.
- **Fecha**: 2026-12-07

## Qué revisa el auditor

En solo lectura se revisaron el handoff, la spec, el plan, las tareas, el commit `e644a17620c3fa188cdc84560145319a73e651da`, los ficheros de conexión y sus consumidores, las pruebas aisladas, la entrada `conexion` de CI, la constitución 2.3.0, privacidad, arquitectura y criterios. No se leyeron `.env`, `.garmin_tokens` ni `data/`; no se ejecutó `--local` ni se sincronizó Garmin.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| transferencia | sí | superada | `comprobar.py transferencia specs/0088-base-datos-local/handoff.md`: OK |
| pruebas_conexion.py | sí | superada | ejecución aislada sin red ni `.env` real: todos los casos OK |
| conexion en CI | sí | superada | la matriz ejecuta las mismas pruebas aisladas y devuelve OK |
| ci | sí | fallida | 13/14 obligatorias; `git` falla por bloqueos documentados |
| revisión de consumidores | sí | superada | `datos_bd.py` y `notas_local.py` usan `conectar()`; `build_dashboard.py` delega en `datos_dashboard.py` y las puertas de datos; `garmin_sync.py` y `garmin_details.py` usan `datos_bd.BD` |
| revisión de TLS y errores | sí | superada | loopback sin TLS, otros hosts con contexto TLS; los errores no interpolan la cadena |
| revisión documental | sí | fallida | `ARQUITECTURA.md` aún afirma Supabase exclusivo en el diagrama, tabla y descripción del plan/sincronización |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| P1 | P1 | `specs/0088-base-datos-local/handoff.md` y auditoría | El handoff declara `c1538d8...` como commit base, pero la auditoría solicitada y este informe usan `e644a176...`. | El handoff identifica c1538; `e644a17` es posterior y cambia handoff/tasks. | El informe no queda asociado sin ambigüedad al commit de implementación exacto. | Corregir el handoff para declarar el commit que se quiere auditar y regenerar la auditoría sobre ese commit. | abierto |
| P2 | P1 | `ARQUITECTURA.md:22,26,45,51` | La documentación principal sigue describiendo Supabase como único destino, contradiciendo la constitución 2.3.0, privacidad y el comportamiento implementado. | El texto dice «Supabase» exclusivo, mientras `plan_bd.url_base()` selecciona `.env` y la spec 0088 define PostgreSQL local. | Puede provocar uso incorrecto, revisión incompleta y regresiones al mantener el sistema. | Actualizar arquitectura y regenerar la documentación; añadir criterios 0088 coherentes. | abierto |
| P3 | P1 | `comprobar.py ci` / historial Git | La matriz obligatoria no está completamente superada. | `git` devuelve 10 errores: 9 ámbitos 0087, `core.hooksPath` absoluto y merge sin etiqueta. | El cambio no puede declararse integrado conforme a la política Git. | Resolver o aceptar explícitamente estos bloqueos en una fase separada y repetir CI; no usar `--no-verify`. | abierto |

## Veredicto

`BLOQUEADA`: hay una discrepancia de commit base, documentación arquitectónica contradictoria y una comprobación obligatoria de CI fallida. La implementación de conexión, el aislamiento de fallback, TLS y sanitización pasan las pruebas aisladas, pero no se autoriza la integración hasta cerrar P1–P3 y repetir la auditoría.
