# Informe de auditoría 0088

- **Spec**: 0088-base-datos-local
- **Commit auditado**: c7f1c6d4afa91bdd6b8b4232dae80e68397433e3
- **Commit anterior**: e644a17620c3fa188cdc84560145319a73e651da
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: crítico
- **Justificación del riesgo**: cambia el destino de lectura y escritura de datos de Garmin y del plan, incluyendo la sincronización.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 1
- **Verificación final**: no
- **CI**: `comprobar.py ci`: 13/14 comprobaciones obligatorias superadas; `git` sigue fallando por los 9 commits con ámbito 0087, `core.hooksPath` absoluto y merge `dddbed9` sin etiqueta. `conexion` pasa.
- **Fecha**: 2026-12-07

## Qué revisa el auditor

En solo lectura se revisó el diff entre `e644a17620c3fa188cdc84560145319a73e651da` y `c7f1c6d4afa91bdd6b8b4232dae80e68397433e3`, el handoff, la spec, el plan, las tareas, la conexión y sus consumidores, las pruebas aisladas, CI, constitución 2.3.0, privacidad, arquitectura y criterios. No se leyeron `.env`, `.garmin_tokens` ni `data/`; no se ejecutó `--local` ni se sincronizó Garmin.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| transferencia | sí | superada | `comprobar.py transferencia`: OK |
| pruebas_conexion.py | sí | superada | pruebas aisladas sin red ni `.env` real |
| conexion en CI | sí | superada | la matriz ejecuta las pruebas aisladas |
| ci | sí | fallida | 13/14 obligatorias; falla `git` por bloqueos documentados |
| corrección P1 | sí | superada | handoff y auditoría apuntan a `c7f1c6d` |
| corrección P2 | sí | superada | `ARQUITECTURA.md` documenta Supabase o PostgreSQL local seleccionables por `.env` |
| TLS y errores | sí | superada | loopback sin TLS, otros hosts con TLS y errores sin cadena |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| P1 | P1 | `handoff.md` | Corregido: el handoff y la auditoría usan el mismo commit `c7f1c6d`. | Revisión del handoff y del diff. | La auditoría queda asociada al commit corregido. | Mantener la asociación. | corregido |
| P2 | P1 | `ARQUITECTURA.md` | Corregido: se documentan ambos destinos y la selección por `.env`. | Cambios entre `e644a17` y `c7f1c6d`. | Se elimina la contradicción documental. | Mantener la documentación al día. | corregido |
| P3 | P1 | `comprobar.py ci` / historial Git | La matriz obligatoria sigue fallando en `git` por bloqueos históricos. | 9 ámbitos 0087, `core.hooksPath` absoluto y merge sin etiqueta; no se reescribió historial. | No permite declarar el cambio integrable según la política Git. | Resolver o aceptar explícitamente el bloqueo y repetir CI. | abierto |

## Veredicto

`BLOQUEADA`: P1 y P2 están corregidos, pero P3 mantiene una comprobación obligatoria de CI fallida. No se autoriza la integración hasta resolver o aceptar explícitamente el bloqueo Git y repetir la matriz.
