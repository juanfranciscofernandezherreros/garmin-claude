# Modelo de datos

La base local conserva el esquema `garmin` y las mismas 13 tablas. No se modifica el modelo de negocio; cambia el destino seleccionable.

## Configuración

- `connection_string`: secreto en `.env`, obligatorio y nunca se muestra.
- `host`: se clasifica como loopback (`localhost`, `127.0.0.1`, `::1`) o remoto para decidir TLS.
- `database`: `garmin` en el destino local.
- `schema`: `garmin`.
