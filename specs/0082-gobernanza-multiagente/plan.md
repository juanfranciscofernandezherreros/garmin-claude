# Plan de implementación: Gobernanza multiagente Codex y Claude

**Carpeta**: `specs/0082-gobernanza-multiagente/` | **Fecha**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Estado del plan**: aprobado por el propietario el 2026-12-07 en el chat; materializado en la rama `feature/0082-gobernanza-multiagente` (commit `5eb03a3`).

**Modificación autorizada (2026-12-07, auditoría AUD-001)**: el propietario autoriza desactivar los commits automáticos de la extensión `git` en `.specify/extensions/git/git-config.yml` y ajustar `.claude/rules/git.md` en consecuencia, porque los scripts oficiales hacen `git add .`. No se editan scripts ni skills oficiales. Detalle en [analysis.md](analysis.md).

## Resumen

Integrar Codex como agente de análisis y planificación y Claude Code como agente de implementación, mediante un único proceso Spec-Driven Development. Reutilizar la constitución, plantillas, reglas, especificaciones versionadas y mecanismos de Git existentes. Integración manual, sin orquestadores, servicios adicionales ni nuevas dependencias de ejecución de la aplicación.

## Contexto técnico

- **Lenguaje/versión**: Markdown, TOML y configuración de agentes; Python 3.14 de `.venv` para comprobaciones.
- **Dependencias**: Spec Kit 1.4.6, Codex CLI, Claude Code, Git, PowerShell y Git Bash.
- **Almacenamiento**: archivos versionados en Git. No se modifica Supabase.
- **Pruebas**: `comprobar.py`, pruebas de comportamiento y transferencia manual.
- **Plataforma**: Windows 11.
- **Tipo**: evolución de gobernanza de desarrollo asistido por IA.
- **Rendimiento**: no aplica a la aplicación.
- **Restricciones**: no modificar lógica deportiva, sincronizar Garmin, introducir credenciales, acceder innecesariamente a datos de salud, trabajar sobre main, saltarse hooks, publicar sin autorización ni duplicar reglas/especificaciones.
- **Alcance**: configuración de agentes, constitución, proceso SDD y documentación.

## Comprobación de la constitución

| Principio | Evaluación | Justificación |
|---|---|---|
| I. La media maratón manda | Cumple | Aportación indirecta de calidad del software. |
| II. Privacidad | Cumple | No requiere datos personales ni deportivos. |
| III. Decide el usuario | Cumple | Se mantienen todas las aprobaciones. |
| IV. En español | Cumple | Documentación e instrucciones en español. |
| V. Un solo sitio para cada dato | Cumple | Constitución y especificaciones compartidas. |
| VI. Una interfaz, todas las salidas | No aplica | No se modifica ninguna interfaz. |
| VII. Verificado y documentado | Cumple en diseño | Se conservan comprobaciones y registro obligatorio. |
| VIII. Control de versiones | Cumple en diseño | Se mantienen ramas, hooks y autorizaciones. |

Puerta previa a investigación: compatible en diseño. Puerta posterior al diseño: compatible, condicionada a verificar instalación real y controles Git. No se considera verificada la implementación hasta ejecutar las comprobaciones.

## Fase 0. Investigación técnica

### D001 — Integración de Codex con Spec Kit

Utilizar la integración oficial compatible con la versión instalada. Comprobar versión, integraciones y opciones CLI. No reinicializar ni sobrescribir personalizaciones. Verificar coexistencia de agentes y carpeta `.specify/` compartida. Véase [research.md](research.md).

### D002 — Fuente común de instrucciones

Crear `AGENTS.md` como entrada de Codex y referencia común. La constitución es la autoridad principal. `CLAUDE.md` conserva la memoria técnica y las instrucciones específicas de Claude, con referencia explícita al contrato compartido. Codex reutiliza las reglas aplicables de `.claude/rules/`.

### D003 — Separación de responsabilidades

Codex: análisis funcional y arquitectónico, especificación, planificación, tareas y análisis de coherencia. Claude: implementación, pruebas, corrección, documentación, registro y cierre. Usuario: aprobaciones de spec, plan e integración. Se conserva el flujo existente con Claude cuando Codex no esté disponible.

### D004 — Transferencia manual

Mediante rama y artefactos SDD existentes. Sin JSON de comunicación, base de datos de agentes ni protocolo nuevo. El receptor verifica estado Git, spec, plan, tareas y aprobaciones.

### D005 — Seguridad y gobernanza

Conservar controles Git comunes. El hook específico de Claude no se presume aplicable a Codex. Codex respeta restricciones mediante instrucciones compartidas y controles disponibles; Markdown no es una barrera de seguridad infalible.

### D006 — Protección de personalizaciones

Verificar que la instalación no altera indebidamente numeración de cuatro cifras, plantillas españolas, extensión Git, configuración de commits, constitución ni comandos Claude. Ante modificación inesperada, detenerse y analizar.

## Fase 1. Diseño técnico

1. **Contrato común**: `AGENTS.md`, con jerarquía, referencias a constitución y reglas, roles, flujo SDD, restricciones Git y privacidad, transferencia, condiciones de parada y comprobaciones. Sin duplicar constitución o requisitos de producto.
2. **Claude**: actualizar `CLAUDE.md` para reconocer contrato común. Mantener convenciones, hooks y configuración. Comprobar aprobaciones antes de implementar.
3. **Codex**: instalar o habilitar integración oficial compatible con 1.4.6; comprobar instrucciones y skills generados (ruta prevista `.agents/skills/`, no confirmada localmente). Habilitar Specify, Clarify, Plan, Tasks y Analyze; no ejecutar Implement en su rol habitual.
4. **Constitución**: actualizar de 2.1.0 a 2.2.0 según plan aprobado, añadiendo principio de colaboración multiagente sin eliminar o debilitar principios vigentes: autoridad única, separación, artefactos versionados, aprobación humana y alternativa Claude.
5. **SDD**: adaptar `.claude/rules/sdd.md`. Conservar estados borrador, aprobada, en curso, cerrada, descartada y sustituida. Registrar aprobaciones humanas en los artefactos, sin cambiar requisitos silenciosamente.
6. **Transferencia**: el propietario indica número de spec, rama activa, fase completada y siguiente fase autorizada. El receptor contrasta los documentos. Ante discrepancia, falta de aprobación o cambios ajenos, detiene la operación afectada.
7. **Documentación**: actualizar `ARQUITECTURA.md`, `README.md`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/` y `specs/README.md`. Regenerar `docs/ingenieria-inversa.html` mediante `docs/generar.py`, no a mano. Registrar SC-001 a SC-012 (y FR según plantilla vigente).

## Estructura

```text
specs/0082-gobernanza-multiagente/
  spec.md
  plan.md
  research.md
  quickstart.md
  tasks.md
  analysis.md
  handoff.md
```

`analysis.md` y `handoff.md` son auxiliares de entrega. No se necesita modelo de datos ni contratos API. En raíz: `AGENTS.md` nuevo, `CLAUDE.md`, `.specify/memory/constitution.md`, `.claude/rules/sdd.md`, archivos de integración Codex generados y documentación. `comprobar.py` solo se adaptará si resulta necesario conservar comprobaciones existentes. Nuevos controles avanzados quedan fuera de alcance.

## Estrategia de verificación

- **V01**: sesiones nuevas de ambos agentes; identificar constitución, rol, Git, privacidad y aprobaciones.
- **V02**: petición ficticia a Codex; generar spec, plan y tareas, sin cambios de producción.
- **V03**: transferir spec ficticia aprobada a Claude en entorno aislado; continuar sin historial de Codex.
- **V04**: casos negativos de main, spec o plan sin aprobar, cambios ajenos, fuera de alcance, contradicción y publicación sin permiso.
- **V05**: `comprobar.py git`, `specs`, `reglas`, `docs`, `coherencia` y aplicables; `build_dashboard.py` sin sincronización; navegador según constitución. Usar entorno local autorizado sin divulgar datos personales.
- **V06**: verificar doce criterios, actualizar documentación y registrar incidencias; no cerrar con verificaciones pendientes.

## Plan de reversión

Antes de integrar, conservar cambios en su rama; no modificar main si falla; no borrar cambios ajenos ni reescribir historial. Después de integrar, si es necesario, revertir mediante nueva rama y SDD. Sin reversión de base de datos: no hay migraciones.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Spec Kit modifica plantillas | Inspeccionar diff antes de continuar. |
| Codex no encuentra reglas | Sesiones nuevas y referencias explícitas. |
| Duplicidad de reglas | Constitución única. |
| Codex implementa fuera de rol | Instrucciones y pruebas negativas. |
| Claude altera requisitos | Aprobaciones y revisión de diferencias. |
| Pérdida de contexto | Rama y artefactos versionados. |
| Trabajo simultáneo | Un agente activo por cambio. |
| Exposición de datos | Pruebas sin información sensible. |

## Seguimiento de la complejidad

No se proponen incumplimientos de la constitución ni frameworks multiagente, nuevas bases de datos, servicios o procesos automáticos.

## Puerta de salida

Plan aprobado explícitamente por el propietario. Tareas y análisis documental preparados en [tasks.md](tasks.md) y [analysis.md](analysis.md). El inicio de implementación local requiere comprobar los bloqueos operativos y materializar los documentos conforme a la política Git. No existe autorización de publicación.
