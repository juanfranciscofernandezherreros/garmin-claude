# Contrato funcional

## Lectura

- `descargar_plan`: recibe intervalo; devuelve sesiones, frescura y recuentos; no escribe en Garmin.
- `comparar_plan`: devuelve diferencias clasificadas, conflictos y decisiones pendientes; no escribe en Garmin.
- `estado_sincronizacion`: devuelve última descarga, comparación, pendientes, conflictos e inciertas.

## Aplicación

- `preparar_sincronizacion`: recibe diferencias seleccionadas y devuelve dirección, cantidad y bloqueos; no escribe.
- `confirmar_sincronizacion`: recibe selección confirmada y devuelve resultado individual.
- `resolver_operacion_incierta`: consulta o registra una resolución explícita; nunca reenvía automáticamente.

## Invariantes

- Se usa siempre el usuario actual; no se acepta un usuario en la petición.
- Descargar, comparar y consultar no escriben en Garmin.
- Toda escritura exige confirmación explícita.
- Los estados inciertos bloquean el reenvío automático.
- No se devuelven credenciales, cadenas de conexión ni respuestas completas de Garmin.
