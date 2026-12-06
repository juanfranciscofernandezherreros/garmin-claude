# Plan de implementación: CLAUDE.md corto como memoria técnica

**Carpeta**: `specs/0079-claude-md-corto/` | **Fecha**: 2026-12-06 | **Spec**: [spec.md](spec.md) | **Rama**: `docs/0079-claude-md-corto`

## Resumen

Se sustituye `CLAUDE.md` por el borrador que aprobó el usuario (≤ 40 líneas). Lo que sale se reubica (tabla de abajo), la constitución pasa a 2.0.0 como fuente de las reglas de producto y `specs/README.md` gana «Estado del producto». No cambia código.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Markdown y JSON; Python del `.venv` solo para `comprobar.py` y `docs/generar.py`

**Dependencias principales**: ninguna

**Almacenamiento**: N/A

**Pruebas**: `comprobar.py specs`; recuento de líneas; lectura de la tabla de reubicación; `git diff main` sin código; generación sin sincronizar

**Plataforma**: Windows 11

**Tipo de proyecto**: proceso y documentación

**Restricciones**: no perder ningún punto; no tocar código

## Comprobación de la constitución (Constitution Check)

| Principio | Antes | Después del diseño |
|---|---|---|
| I. La media manda | No aplica: no aporta directamente | Igual; el I gana «al explicar una sesión, di qué aporta» (venía de `CLAUDE.md`) |
| II. Privacidad | Cumple | Cumple |
| III. Decide el usuario | Cumple: borrador enseñado y aprobado; el cambio de gobierno lo pide el usuario | Cumple; el III gana «lo que no se toca sin preguntar» y la rutina manual |
| IV. En español | Cumple | Cumple |
| V. Un solo sitio para cada dato | Cumple: cada punto queda en un sitio | Cumple |
| VI. Una interfaz, todas las salidas | No aplica | Igual |
| VII. Verificado y documentado | Cumple | Cumple; gana «nunca a mano `docs/ingenieria-inversa.html`» |
| VIII. Git | Cumple: rama `docs/0079-claude-md-corto`, commits por fase | Cumple |

Gobierno: cambia quién manda (constitución sobre `CLAUDE.md`) → versión **mayor**, 2.0.0, aprobada por el usuario.

## Reubicación de lo que sale de `CLAUDE.md`

| Punto del `CLAUDE.md` antiguo | Sitio nuevo |
|---|---|
| Tabla de reglas | `ARQUITECTURA.md` (fila `.claude/rules/`, ya lista todas) y las propias reglas, que se cargan solas |
| Idioma (también cierres y tarjetas) | `CLAUDE.md` nuevo (convenciones) y constitución IV |
| Objetivo de la temporada y valoración de sesiones | `CLAUDE.md` nuevo (1) y constitución I (con «di qué aporta») |
| Entorno (Windows, rutas `\` y `/c/…`) | Constitución, «Restricciones técnicas» |
| Cambios: verificar a 375 px, documentar, README, `docs/generar.py` | Constitución VII (con «nunca a mano») y `CLAUDE.md` nuevo (probar) |
| Commits y GitHub | `git.md` y constitución VIII; `CLAUDE.md` nuevo lo cita |
| Rutina manual (nada programado, un solo skill, `/speckit-*` del usuario, no sincronizar si solo se pide ver) | Constitución III |
| Ficheros clave | `ARQUITECTURA.md` §2 (inventario) y `CLAUDE.md` nuevo (stack) |
| Lo que no hay que tocar sin preguntar | Constitución III |

## Ficheros que cambian

```text
CLAUDE.md                          # el borrador aprobado
.specify/memory/constitution.md    # 2.0.0: gobierno, I, III, VII y restricciones
.claude/rules/sdd.md               # quién manda
.claude/rules/pasar-a-main.md      # «(CLAUDE.md)» → «(regla git.md)»
specs/README.md                    # quién manda y «Estado del producto»
docs/fuente/ficheros.json, docs/fuente/cuerpo.html, ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json
```
