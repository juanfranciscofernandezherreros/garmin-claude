# Modelo de datos: base de datos local

Esta spec no introduce entidades de negocio ni datos reales. Define únicamente configuración y estados de conexión.

## ConfiguracionLocal

- `connection_string`: valor secreto no versionado; obligatorio para intentar conectar; nunca se muestra completo.
- `environment`: identificador no sensible del entorno; debe distinguir local de producción.

## EstadoConexion

- `estado`: ausente, inválida, inaccesible, conectada o sin_datos.
- `mensaje`: diagnóstico seguro sin credenciales ni cadena completa.
