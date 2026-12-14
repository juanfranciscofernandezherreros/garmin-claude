# Especificación: IMC en la báscula

**Carpeta**: `specs/0101-imc-bascula/`

**Creada**: 2026-12-14

**Estado**: en curso

**Petición**: lo que pidió el usuario: «guárdalo a partir de ahora», sobre el IMC que da su báscula y que hoy no se puede guardar.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Apuntar el IMC con la medición (Prioridad: P1)

Al dictar los datos de la báscula en el chat, el IMC se guarda junto al resto de la medición de ese día.

**Por qué esta prioridad**: es lo pedido; sin guardarlo, el dato se pierde.

**Prueba independiente**: guardar una medición sintética con IMC desde la orden de la báscula y leerla después.

**Escenarios de aceptación**:

1. **Dado** un día sin medición, **cuando** se guarda una medición con IMC, **entonces** la lista de mediciones lo muestra.
2. **Dado** un día con medición sin IMC, **cuando** se guarda solo el IMC, **entonces** se añade y los demás campos se conservan.
3. **Dado** un IMC fuera de los límites admitidos, **cuando** se intenta guardar, **entonces** se rechaza con un mensaje claro y no cambia nada.

---

### Historia 2 - Verlo en la pestaña Peso (Prioridad: P2)

La pestaña Peso enseña el IMC de la última medición, su diferencia con la anterior que lo tenga y su columna en el historial.

**Por qué esta prioridad**: guardar ya conserva el dato; verlo permite seguirlo.

**Prueba independiente**: abrir Peso con mediciones sintéticas, unas con IMC y otras sin él.

**Escenarios de aceptación**:

1. **Dado** que la última medición tiene IMC, **cuando** se abre Peso, **entonces** aparece con las demás medidas y en el historial.
2. **Dado** que hay mediciones antiguas sin IMC, **cuando** se abre Peso, **entonces** salen sin valor, sin ceros ni cálculos inventados.

### Casos límite

- Medición sin IMC: no se calcula a partir del peso ni se copia de la anterior.
- Primera medición con IMC: se muestra sin diferencia.
- A 375 px, la columna nueva no provoca scroll horizontal de la página.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE permitir guardar el IMC como un campo opcional más de la medición de la báscula, con un decimal y admitiendo coma o punto.
- **FR-002**: El sistema DEBE rechazar un IMC menor que 10 o mayor que 80.
- **FR-003**: El sistema DEBE conservar las mediciones existentes y el IMC ya guardado cuando se actualizan otros campos.
- **FR-004**: El sistema DEBE guardar el valor que da la báscula, sin calcularlo ni estimarlo.
- **FR-005**: La pestaña Peso DEBE mostrar el IMC con su diferencia frente a la medición anterior que lo tenga, marcando la bajada como mejora, igual que el peso.
- **FR-006**: El historial de mediciones DEBE incluir el IMC.
- **FR-007**: La regla para apuntar la báscula desde el chat DEBE incluir el IMC entre sus campos.

### Datos implicados *(si el cambio toca datos)*

- **IMC**: índice de masa corporal que da la báscula en cada medición; se guarda con ella en la base local, por usuario.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: una medición con IMC se guarda y se lee con el mismo valor.
- **SC-002**: tras el cambio, las mediciones anteriores conservan todos sus valores.
- **SC-003**: la pestaña Peso enseña el IMC en escritorio y a 375 px, sin scroll horizontal y sin errores de consola.
- **SC-004**: `comprobar.py ci` y las pruebas de la web terminan en OK.

## Supuestos

- Solo se ve en la pestaña Peso y sin gráfico propio; Resumen, Nutrición y el plan no cambian.
- No hay meta de IMC.
- El IMC que el usuario dictó el día de la creación de esta spec se apunta una vez esté el cambio en su dashboard.

## Datos sensibles *(obligatorio)*

- Es un dato de salud: solo en la base local y filtrado por usuario. Los valores reales no van a git, pruebas, specs ni registros; las pruebas usan datos sintéticos.
- La base real necesita ampliarse para el campo nuevo: se hace tras una copia verificada y con permiso del usuario.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Gráfico de evolución del IMC en la pestaña Peso | Alcance inicial | baja | pendiente |
| P2 | Arreglar la prueba de Vitest de la pestaña Plan, que falla en `main` | Verificación (T014) | media | pendiente |
| P3 | Poner al día la ingeniería inversa (0099, 0100 y 0101); el propietario manda dejarlo | Verificación (T018) | baja | pendiente |
| P4 | `core.hooksPath` como ruta absoluta hace fallar `comprobar.py git` | Verificación (T014) | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-14 — creada.
- 2026-12-14 — el propietario aprueba la especificación.
- 2026-12-14 — el propietario aprueba el plan técnico («apruebo el plan»).
- 2026-12-14 — el propietario manda pasarla a main («pasalo»), con los dos fallos ajenos en rojo y sin auditoría independiente; la spec queda en curso.
