# Especificación: Cambiar de pestaña sin recalcular cuando nada ha cambiado

**Carpeta**: `specs/0090-pestanas-sin-recalcular/`

**Creada**: 2026-12-08

**Estado**: cerrada

**Petición**: «Sí, arréglalo», sobre: «que cambiar de pestaña no recalcule todas las vistas cada vez».

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Cambiar de pestaña sin trabajo repetido (Prioridad: P1)

En el dashboard de siempre, cada cambio de pestaña pregunta si hay datos nuevos. Hoy, aunque no los haya, vuelve a calcular todo lo que enseñan las pestañas y a enviarlo entero a la página. Cuando nada ha cambiado, no debe hacer ninguna de las dos cosas.

**Por qué esta prioridad**: es la molestia que se nota desde la spec 0089: entre 1,2 y 1,6 segundos por cambio de pestaña.

**Prueba independiente**: abrir el dashboard, cambiar de pestaña varias veces sin tocar nada y medir tiempo y tamaño de lo recibido.

**Escenarios de aceptación**:

1. **Dado** el dashboard abierto y sin cambios en los datos, **cuando** se cambia de pestaña, **entonces** la pestaña se pinta con lo que ya hay, sin recalcular ni volver a recibir los datos.
2. **Dado** el mismo caso, **cuando** se compara con la versión anterior, **entonces** las diez pestañas dicen lo mismo.

---

### Historia 2 - Los cambios reales se siguen viendo (Prioridad: P1)

Lo que hoy aparece al cambiar de pestaña sigue apareciendo: una nota o una comida apuntada, un peso, un cambio del plan, una sincronización o el paso a un día nuevo.

**Por qué esta prioridad**: ir más rápido no sirve si se enseñan datos viejos.

**Prueba independiente**: con datos inventados, provocar cada cambio con la página abierta, cambiar de pestaña y comprobar que aparece.

**Escenarios de aceptación**:

1. **Dado** el dashboard abierto, **cuando** cambia algún dato y se cambia de pestaña, **entonces** la página recibe los datos nuevos y los enseña.
2. **Dado** el dashboard abierto el día anterior, **cuando** se cambia de pestaña pasada la medianoche, **entonces** «hoy», «mañana» y lo calculado corresponden al día nuevo.
3. **Dado** el botón de recargar, **cuando** se pulsa, **entonces** se vuelve a leer y a recibir todo, haya cambios o no.

### Casos límite

- Si la base no responde, se mantiene el aviso actual con «Reintentar» y lo último que había.
- Si el programa del dashboard se reinicia con la página abierta, el siguiente cambio de pestaña recibe los datos completos.
- Dos pestañas del navegador abiertas: cada una se pone al día por su cuenta.
- Un cambio que llega mientras otro cambio de pestaña está en curso no se pierde.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: Lo que enseñan las pestañas DEBE calcularse como mucho una vez por cada versión de los datos y día, no en cada cambio de pestaña.
- **FR-002**: Si la página ya tiene la versión vigente de los datos, la respuesta a un cambio de pestaña DEBE decirlo sin enviar los datos otra vez.
- **FR-003**: Cualquier cambio que hoy se ve al cambiar de pestaña DEBE seguir viéndose igual, incluido el cambio de día.
- **FR-004**: El botón de recargar DEBE volver a leer y entregar todos los datos.
- **FR-005**: Los avisos, los errores y las defensas de acceso a los datos NO DEBEN cambiar.
- **FR-006**: El alcance es el dashboard de siempre, el que está activo. La página abierta como fichero y las apps no cambian.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Con los datos sin cambiar, un cambio de pestaña recibe menos de 1 KB, frente a los 6,4 MB actuales.
- **SC-002**: Con los datos sin cambiar, no se ejecuta ningún cálculo de vistas (comprobado con una prueba).
- **SC-003**: En el ordenador del usuario, un cambio de pestaña sin cambios tarda al menos 0,5 segundos menos que ahora.
- **SC-004**: Cada cambio de datos de la historia 2 y el cambio de día aparecen al cambiar de pestaña, en una prueba con datos inventados.
- **SC-005**: `comprobar.py ci` sale en OK y la generación sin sincronizar termina con plan, coherencia, dashboard, navegador y servidor en OK; las diez pestañas no tienen errores de consola.

## Supuestos

- La forma de saber si hay datos nuevos es la que ya usa el programa; no se cambia qué se considera un cambio.
- Se sigue consultando la base en cada cambio de pestaña: es lo que garantiza que no se vean datos viejos.

## Datos sensibles *(obligatorio)*

- Los datos que ya viajan entre el programa y la página, solo dentro del ordenador. No se añade ningún destino ni se escriben datos en ficheros o registros. La marca de versión no debe permitir deducir ningún dato.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Pintar la pestaña al momento y consultar la base después, para que el cambio sea instantáneo | Cambia cuándo se ven los datos nuevos; decisión aparte | media | pendiente |
| P2 | Lo mismo en la web conectada a la API (`GARMIN_LEGACY_DASHBOARD=0`), que no está activada | Fuera de FR-006 | baja | pendiente |
| P3 | Anotar en la spec 0089 que P9, P10 y P13 quedaron vistos al pasarla a `main` | Quedó sin registrar | baja | pendiente |
| P4 | Medir con datos reales cuánto tarda ahora un cambio de pestaña (SC-003) y repetir la generación y las pestañas (SC-005) | Solo se puede en la carpeta principal tras el «pásalo» | alta | pendiente |

## Registro de cambios de la spec

- 2026-12-08 — creada.
- 2026-12-08 — el propietario aprueba la spec.
- 2026-12-08 — plan, tareas y análisis preparados; plan pendiente de aprobación.
- 2026-12-08 — el propietario aprueba el plan.
- 2026-12-08 — implementada y verificada con datos inventados; SC-003 queda por medir tras el «pásalo» (P4).
- 2026-12-08 — cerrada.
