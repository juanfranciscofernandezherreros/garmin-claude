# Investigación

- Motor: PostgreSQL 19 local confirmado.
- Cliente: `pg8000`, ya usado por el proyecto.
- Selección: `.env`, sin cambiar código.
- TLS: loopback sin cifrado; cualquier otro host conserva TLS.
- Pruebas: base local real con lectura y escritura autorizadas por el propietario; no se leen secretos durante la planificación.
