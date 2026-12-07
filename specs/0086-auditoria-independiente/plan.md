# Plan de implementación: Auditoría independiente y revisión de implementaciones

**Carpeta**: `specs/0086-auditoria-independiente/` | **Fecha**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Resumen

Se añadirá un flujo verificable para que Codex audite en solo lectura los cambios implementados por Claude Code. Reutilizará el handoff y CI existentes, añadirá validación determinista de informes y mantendrá el veredicto ligado al commit exacto.

## Contexto técnico

**Lenguaje/versión**: Python 3 del `.venv`; Markdown y YAML para artefactos y CI.

**Dependencias principales**: `comprobar.py`, workflow `.github/workflows/ci.yml`, Git y herramientas existentes; no se añadirán dependencias externas.

**Pruebas**: `comprobar.py auditoria`, `comprobar.py ci`, `comprobar.py transferencia`, `comprobar.py git` y pruebas aisladas en repositorios temporales.

**Restricciones**: solo lectura para Codex; sin Garmin, Supabase de producción, credenciales, orquestación, selección automática de modelos ni cambios del ruleset.

**Alcance**: `comprobar.py`, formato de handoff e informe, documentación de reglas, pruebas aisladas y workflow CI solo donde sea necesario.

## Comprobación de la constitución

- I. La media maratón manda: no aplica; es calidad del proceso.
- II. Privacidad: cumple; usa datos ficticios y no accede a servicios reales.
- III. Decide el usuario: cumple; conserva aprobaciones separadas.
- IV. En español: cumple.
- V. Un solo sitio para cada dato: cumple; reutiliza handoff y comprobaciones.
- VI. Una interfaz, todas las salidas: no aplica al dashboard.
- VII. Verificado y documentado: cumple.
- VIII. Control de versiones: cumple; rama propia y sin push.
- IX. Colaboración: cumple; Codex audita, Claude implementa.

## Investigación y decisiones

No quedan decisiones técnicas indeterminadas: el formato Markdown existente es suficiente para el informe humano y `comprobar.py` será la única validación determinista. No se crean contratos externos ni dependencias nuevas.

## Estructura

```text
specs/0086-auditoria-independiente/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

**Código previsto**:

```text
comprobar.py                         # validador del informe y commit
specs/0084-*/handoff.md              # formato de transferencia reutilizado
specs/0086-*/audit.md                # informe de auditoría versionado
.github/workflows/ci.yml             # reutilización de CI
AGENTS.md / docs/                    # reglas y guía operativa
```

**Decisión de estructura**: concentrar el estado humano en `audit.md`, la lógica objetiva en `comprobar.py` y el traspaso en `handoff.md`; no introducir base de datos, agente ni orquestador.

## Seguimiento de la complejidad

No hay incumplimientos de la constitución que justificar.
