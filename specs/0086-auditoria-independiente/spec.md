# Especificación: Auditoría independiente y revisión de implementaciones

**Carpeta**: `specs/0086-auditoria-independiente/`

**Creada**: 2026-12-07

**Estado**: descartada

**Motivo del descarte**: el propietario decide no mantener el flujo de auditoría independiente como parte del proceso del proyecto.

**Petición**: incorporar un proceso de revisión independiente de las implementaciones realizadas por Claude Code, utilizando Codex como auditor técnico, sin implementar todavía la orquestación automática.

## Escenarios de uso y pruebas

### Historia 1 - Auditoría independiente de una implementación (Prioridad: P1)

Tras completar una implementación, el propietario puede solicitar una auditoría de Codex en una sesión nueva. Codex recibe los artefactos versionados y el handoff, analiza el diff relevante y no modifica código de producción.

**Por qué esta prioridad**: permite detectar errores antes de integrar en `main` y reduce la dependencia de la supervisión técnica manual.

**Prueba independiente**: ejecutar una auditoría sobre una copia aislada con un defecto deliberado y comprobar que el informe lo identifica con evidencia.

**Escenarios de aceptación**:

1. **Dado** un handoff válido y un commit de implementación, **cuando** Codex inicia la auditoría en modo solo lectura, **entonces** analiza la spec, el plan, las tareas, el diff, las reglas y los resultados de CI sin modificar código de producción.
2. **Dado** un commit con un defecto funcional deliberado, **cuando** se audita, **entonces** el informe contiene un hallazgo verificable con identificador, gravedad, fichero y líneas, evidencia, impacto y propuesta de resolución.

---

### Historia 2 - Veredicto y bloqueo proporcional (Prioridad: P1)

El proceso produce un veredicto inequívoco asociado al commit exacto auditado: `APROBADA`, `APROBADA CON OBSERVACIONES` o `BLOQUEADA`.

**Por qué esta prioridad**: evita integrar cambios con defectos críticos o altos y permite aplazar observaciones menores con aceptación explícita.

**Prueba independiente**: auditar cambios con hallazgos P0/P1, con P2/P3 y sin hallazgos, y comprobar el veredicto correspondiente.

**Escenarios de aceptación**:

1. **Dado** un hallazgo P0 o P1, **cuando** se emite el informe, **entonces** el veredicto es `BLOQUEADA` y la integración queda impedida hasta verificar la corrección.
2. **Dado** únicamente hallazgos P2/P3 aceptados por el propietario, **cuando** se emite el informe, **entonces** el veredicto puede ser `APROBADA CON OBSERVACIONES`.
3. **Dado** que no existen hallazgos, **cuando** se completa la revisión y CI es correcto, **entonces** el veredicto es `APROBADA`.

---

### Historia 3 - Corrección y nueva verificación (Prioridad: P1)

Claude Code recibe los hallazgos bloqueantes, corrige la implementación y prepara un nuevo handoff. Codex verifica las correcciones y comprueba que la auditoría anterior no se reutiliza si cambió el commit.

**Por qué esta prioridad**: cierra el ciclo de calidad sin crear un segundo sistema de transferencia.

**Prueba independiente**: corregir un defecto en una copia aislada, ejecutar las comprobaciones aplicables y repetir la auditoría sobre el nuevo commit.

**Escenarios de aceptación**:

1. **Dado** un informe bloqueado, **cuando** Claude corrige los P0/P1 y ejecuta las comprobaciones, **entonces** Codex puede emitir un nuevo veredicto asociado al nuevo commit.
2. **Dado** un informe cuyo commit auditado no coincide con `HEAD`, **cuando** se intenta usarlo para integrar, **entonces** se rechaza como obsoleto y se requiere nueva auditoría.
3. **Dado** que se alcanzan dos ciclos de corrección y una verificación final sin resolver un bloqueo, **entonces** el proceso termina como `BLOQUEADA` y requiere decisión del propietario.

---

### Historia 4 - Auditoría proporcional al riesgo (Prioridad: P2)

Cada cambio se clasifica como menor, funcional o crítico según su impacto. Los cambios menores pueden quedar cubiertos por comprobaciones automáticas; los funcionales requieren auditoría según impacto y los críticos requieren auditoría independiente.

**Por qué esta prioridad**: reduce consumo de contexto y tiempo sin rebajar las garantías para cambios de riesgo alto.

**Prueba independiente**: clasificar tres cambios representativos y comprobar que cada uno activa el nivel mínimo previsto.

**Escenarios de aceptación**:

1. **Dado** un cambio de documentación sin comportamiento, **cuando** se clasifica, **entonces** puede resolverse con CI y comprobaciones deterministas.
2. **Dado** un cambio funcional o crítico, **cuando** se clasifica, **entonces** se registra si requiere auditoría independiente y por qué.

### Casos límite

- Si faltan el handoff, el commit base, la spec, el plan o los resultados de CI, la auditoría no se considera válida y debe quedar bloqueada o pendiente de información.
- Si el commit cambia después de la auditoría, el informe anterior queda obsoleto.
- Las pruebas que requieren Garmin, Supabase de producción, credenciales o datos personales se omiten con motivo explícito y no se presentan como superadas.
- Las pruebas Git se ejecutan en repositorios temporales aislados y no pueden modificar ramas, etiquetas ni repositorios reales.
- Un hallazgo sin evidencia reproducible no se registra como defecto bloqueante.

## Requisitos

### Requisitos funcionales

- **FR-001**: El sistema DEBE permitir solicitar una auditoría independiente sobre una implementación identificada por su commit completo, utilizando los artefactos versionados y el handoff existente.
- **FR-002**: La auditoría DEBE ejecutarse en modo solo lectura respecto al código de producción y NO DEBE publicar, integrar ni modificar ramas, etiquetas o repositorios reales.
- **FR-003**: El auditor DEBE comprobar requisitos funcionales, criterios de aceptación, plan, tareas, calidad, regresiones, seguridad, privacidad, arquitectura, dependencias, pruebas, CI, reglas Git, alcance y documentación del cambio relevante.
- **FR-004**: Cada hallazgo DEBE incluir identificador, gravedad P0/P1/P2/P3, fichero y líneas afectadas cuando proceda, descripción, evidencia verificable, impacto y propuesta de resolución.
- **FR-005**: El informe DEBE emitir exactamente uno de estos veredictos: `APROBADA`, `APROBADA CON OBSERVACIONES` o `BLOQUEADA`.
- **FR-006**: Los hallazgos P0 y P1 DEBEN producir `BLOQUEADA` hasta que se corrijan y se verifiquen; los P2 y P3 podrán quedar documentados si el propietario acepta aplazarlos.
- **FR-007**: El veredicto DEBE registrar el hash completo del commit auditado y rechazar informes cuyo commit ya no coincida con el cambio que se pretende integrar. **Aclaración aprobada (2026-12-07):** versionar el informe crea commits; el informe sigue vigente si después del commit auditado solo cambian `audit.md` y `handoff.md` de la spec auditada. Un cambio en cualquier otro fichero, confirmado o no, lo invalida.
- **FR-008**: El proceso DEBE reutilizar `handoff.md`, `comprobar.py` y el workflow de CI existentes, sin duplicar la lógica determinista de validación.
- **FR-009**: El flujo DEBE permitir transferir hallazgos a Claude Code, ejecutar las comprobaciones aplicables y solicitar una reauditoría de las correcciones.
- **FR-010**: El proceso DEBE limitar los ciclos a dos correcciones y una verificación final antes de requerir una decisión del propietario.
- **FR-011**: El proceso DEBE clasificar el riesgo como menor, funcional o crítico y registrar qué nivel de auditoría exige cada categoría.
- **FR-012**: El informe DEBE distinguir pruebas superadas, fallidas y omitidas, incluyendo el motivo de cada omisión.
- **FR-013**: Las comprobaciones que usen datos ficticios DEBEN evitar credenciales, datos personales, Garmin Connect y Supabase de producción.
- **FR-014**: La autorización para publicar una rama o abrir una Pull Request DEBE mantenerse separada de la autorización final de merge del propietario.
- **FR-015**: El formato del informe DEBE contener estados y resultados estructurados para que un futuro orquestador pueda solicitar auditorías, interpretar veredictos y transferir hallazgos, sin implementar dicho orquestador.

### Datos implicados

- **Commit auditado**: identificación inmutable del cambio revisado.
- **Artefactos SDD**: spec, plan, tareas, análisis y handoff versionados.
- **Informe de auditoría**: hallazgos, evidencias, veredicto, comprobaciones, omisiones, ciclos y fecha.
- **Resultado de CI**: comprobaciones automáticas y enlace o referencia a su ejecución.
- **Clasificación de riesgo**: nivel y justificación del alcance de revisión.

## Criterios de éxito

### Resultados medibles

- **SC-001**: Una auditoría ejecutada en una copia aislada identifica el defecto deliberado y conserva evidencia reproducible sin modificar el repositorio original.
- **SC-002**: El 100 % de los informes válidos contiene el commit completo, veredicto inequívoco y todos los campos exigidos para cada hallazgo.
- **SC-003**: El 100 % de los casos con P0/P1 termina bloqueado hasta una reauditoría satisfactoria.
- **SC-004**: Una implementación correcta puede obtener `APROBADA` sin hallazgos artificiales y con las comprobaciones realmente ejecutadas diferenciadas de las omitidas.
- **SC-005**: Un informe asociado a un commit distinto del cambio actual se rechaza como obsoleto en una comprobación determinista.
- **SC-006**: El ciclo de corrección no supera dos reintentos y una verificación final sin producir una decisión explícita de bloqueo.
- **SC-007**: CI y la validación local reutilizan la misma lógica, sin duplicar pruebas deterministas.
- **SC-008**: Ninguna prueba de aceptación requiere credenciales, datos reales o acceso a Garmin Connect o Supabase de producción.

## Supuestos

- La rama de trabajo y la Pull Request siguen las reglas de protección vigentes para `main`.
- El handoff existente se amplía con el estado necesario para solicitar auditoría, sin crear un sistema paralelo.
- Codex dispone de una sesión nueva y acceso de lectura al repositorio, historial, CI y artefactos versionados.
- La integración continúa requiriendo la autorización explícita del propietario mediante la política vigente de «pásalo».
- Un cambio de commit invalida cualquier informe anterior aunque el contenido funcional parezca equivalente, con la única excepción de los commits que solo tocan `audit.md` y `handoff.md` de esa spec (FR-007).

## Datos sensibles

- La auditoría NO DEBE acceder a credenciales, tokens, archivos `.env`, Garmin Connect, Supabase de producción ni datos deportivos o personales reales.
- Los escenarios de prueba utilizarán repositorios temporales aislados y datos ficticios. Los informes solo conservarán la evidencia mínima necesaria y no incluirán secretos.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Orquestación automática de agentes y modelos | Objetivo estratégico 0086 | baja | pendiente |
| P2 | Selección automática de modelos según riesgo | Preparación para futura orquestación | baja | pendiente |
| P3 | Modificación del ruleset de `main` para exigir el check de auditoría | Protección de main | media | pendiente |
| P4 | Auditoría real de Codex en una sesión nueva sobre una copia con un defecto deliberado (SC-001) | T011 | alta | pendiente |
| P5 | `docs/criterios.md` usa en la 0084 un veredicto fuera de la lista («Cumple en parte») | Cierre de la 0086 | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-07 — creada a partir del diagnóstico y propuesta aprobados por el propietario.
- 2026-12-07 — el propietario aprueba la spec.
- 2026-12-07 — el propietario aprueba el plan.
- 2026-12-07 — el propietario aprueba las tareas y autoriza implementar.
- 2026-12-07 — Claude Code recibe el handoff de Codex (210c72a, transferencia en OK) y pasa a `en curso`. Con autorización del propietario, la rama pasa de la carpeta principal a la copia de trabajo de Claude Code y `handoff.md` cambia su copia oficial.
- 2026-12-07 — en T001 aparece que el informe versionado quedaría obsoleto por su propio commit; el propietario aprueba la excepción acotada de FR-007 (solo `audit.md` y `handoff.md` de la spec auditada).
- 2026-12-07 — descartada por el propietario; no se continuará el cierre ni la prueba pendiente P4.
