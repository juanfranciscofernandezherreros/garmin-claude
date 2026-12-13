# Decisiones de diseño

- El esquema de 0098 conserva el borrador temporal y el resultado de publicación, pero la reserva actual recibe solo clave, sesión y fecha. Unir ambas tablas perdería ediciones y dejaría de funcionar tras la limpieza. Persistir la versión revisada independientemente.
- El mapa de plan_diario.py admite una previsión por fecha. Sustituir su valor por una lista rompería nutrición y otros consumidores. Incorporar una proyección diaria adicional. Las actividades ya llegan agrupadas en hechas.
- Calendario.tsx usa una entrada por fecha y selecciona la primera actividad fuera del plan. FichaSesion.tsx busca la primera coincidencia. El día debe contener colecciones y cada sesión tener identidad propia.
- La huella usa recuento y máximo de actualizado. Incluir la nueva tabla y cambiar actualizado en cada transición visible. RevisionSesion.tsx debe refrescar la consulta compartida tras ambas acciones.
- Propuesta de cumplimiento conservadora. Priorizar un vínculo explícito entre actividad y sesión. Sin vínculo, admitir solo una pareja inequívoca de fecha y deporte compatible. En empate conservar ambas listas sin asignar. Nunca usar el nombre como clave.
- No se importan cambios externos de Garmin ni se fusionan publicaciones de PDF independientes. Son P1 y P2 de la spec.
