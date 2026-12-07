# Investigación: base de datos local

## Decisiones

- **Configuración externa**: usar una variable de entorno o fichero local ignorado por Git; no habrá valores reales en el repositorio.
- **Aislamiento**: la conexión local será explícita y no tendrá fallback remoto.
- **Pruebas**: se probarán estados de configuración y conectividad con datos sintéticos.

## Incertidumbres pendientes

- El motor de base de datos local y su formato exacto de conexión se decidirán antes de implementar (P1 de la spec).
- La provisión del motor queda fuera de esta spec.
