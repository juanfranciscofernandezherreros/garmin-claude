# Plan inicial aprobado para 0103

El 15/12/2026 el propietario autorizó la implementación por Codex. Sigue pendiente verificar la viabilidad de Garmin y el coste antes de publicar.

1. Probar primero la viabilidad de Garmin. Inventariar los métodos de garminconnect, comprobar soporte en Node 24, renovación de sesión, límites de ejecución y persistencia segura. Si hace falta un servicio de pago, detener esa vía. No enviar secretos al navegador.
2. Mantener React como cliente y probar rutas de servidor de Next.js en Amplify con el prefijo /api/v1. Revisar la entrega de React bajo el mismo origen. El cliente actual omite credenciales. Cambiar solo el modo nube para enviar sesión del mismo origen, validar CSRF y vincular el identificador autenticado al propietario en servidor. Denegar acceso por defecto y probar políticas de filas y permisos SQL.
3. En una base aislada con datos sintéticos validar esquema, fechas, decimales y restricciones. Empezar por notas, comidas, peso y seguimiento. Comparar respuestas, errores y cambios con FastAPI usando el contrato versionado. Portar después vistas, cálculos, plan, recálculo y sincronización. Sustituir subprocesos Python y rutas Windows.
4. Verificar en preview con datos sintéticos, sin publicidad de datos privados. Medir duración y cuotas. Antes del cambio real, acordar traslado de datos, verificar restauración y reconciliar recuentos. Mantener una única fuente de escritura. Si falla la transición, bloquear escrituras remotas y reconciliar cambios antes de volver a Python.

La arquitectura actual exige loopback y PostgreSQL local. La variante nube requiere aprobar esa excepción sin debilitar el modo local. No desplegar desde main hasta validar autenticación y paridad.
