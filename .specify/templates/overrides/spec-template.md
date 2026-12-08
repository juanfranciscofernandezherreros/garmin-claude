# Especificación: [NOMBRE DEL CAMBIO]

**Carpeta**: `specs/[NNNN-nombre-corto]/`

**Creada**: [FECHA]

**Estado**: borrador

**Petición**: lo que pidió el usuario: "$ARGUMENTS"

<!--
  Plantilla del proyecto garmin-claude (spec 0076). Todo en español.
  Estados: borrador · aprobada · en curso · cerrada · descartada · sustituida por NNNN.
  Sin la aprobación del usuario no se implementa (constitución).
  Mantén los identificadores FR-, SC-, [NEEDS CLARIFICATION: …] tal cual: los usan los comandos /speckit-*.
  Cada cambio se valora por lo que aporta a la media maratón del plan (textos.objetivo); no copies tiempos ni ritmos.
-->

## Escenarios de uso y pruebas *(obligatorio)*

<!--
  Historias de usuario ordenadas por prioridad (P1 la más importante).
  Cada una se puede implementar, probar y enseñar por separado.
  Di en qué pestaña del dashboard (Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas, Peso),
  app (Cordova, nativa, reloj) o proceso (sincronización, generación) se nota.
-->

### Historia 1 - [Título breve] (Prioridad: P1)

[Qué hace o ve el usuario, en lenguaje llano]

**Por qué esta prioridad**: [qué aporta y por qué va primero]

**Prueba independiente**: [cómo se comprueba sola: pestaña, comando o comprobación]

**Escenarios de aceptación**:

1. **Dado** [estado inicial], **cuando** [acción], **entonces** [resultado]
2. **Dado** [estado inicial], **cuando** [acción], **entonces** [resultado]

---

### Historia 2 - [Título breve] (Prioridad: P2)

[Qué hace o ve el usuario]

**Por qué esta prioridad**: [valor]

**Prueba independiente**: [cómo se comprueba sola]

**Escenarios de aceptación**:

1. **Dado** [estado inicial], **cuando** [acción], **entonces** [resultado]

---

[Más historias si hacen falta, cada una con su prioridad]

### Casos límite

- ¿Qué pasa con [límite: sin datos de Garmin, base local apagada, semana sin plan, móvil a 375 px, tema oscuro]?
- ¿Cómo se comporta ante [error]?

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE [capacidad concreta]
- **FR-002**: El sistema DEBE [capacidad concreta]
- **FR-003**: El usuario DEBE poder [interacción clave]

*Ejemplo de requisito sin aclarar:*

- **FR-004**: El sistema DEBE mostrar [NEEDS CLARIFICATION: en qué pestaña o app]

### Datos implicados *(si el cambio toca datos)*

- **[Dato]**: qué representa y de dónde sale (tabla de `garmin`, sección del plan, `dashboard_service.py`…), sin detalles de implementación

## Criterios de éxito *(obligatorio)*

<!-- Medibles y comprobables: comando, pestaña o comprobación de comprobar.py. -->

### Resultados medibles

- **SC-001**: [resultado comprobable, por ejemplo «la pestaña Plan enseña X en escritorio y a 375 px sin scroll horizontal»]
- **SC-002**: [por ejemplo «`comprobar.py coherencia` sale en OK»]
- **SC-003**: [por ejemplo «la generación (`generar_dashboard.py`, sin sincronizar) termina con todo en OK»]

## Supuestos

- [Supuesto razonable tomado porque la petición no lo decía]

## Datos sensibles *(obligatorio)*

<!-- Regla privacidad.md: ¿toca datos de salud, peso, credenciales o la base? ¿Qué no puede salir del ordenador ni ir a git? -->

- [Qué datos toca y cómo se protegen, o «No toca datos personales»]

## Pendientes fuera de alcance

<!--
  Sustituye al backlog.md de las specs antiguas. Una fila por idea que surge y no entra.
  Estados: pendiente · en curso (spec NNNN, Tnnn) · hecho (spec NNNN, Tnnn) · descartado (con motivo).
  Si una tarea resuelve un pendiente de una spec antigua, cítalo en la tarea como NNNN/Bn.
-->

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | … | … | alta / media / baja | pendiente |

## Registro de cambios de la spec

- [FECHA] — creada.
