# Validación local de la spec 0091

Esta guía no accede a .env real, a la base personal, a tokens ni a Garmin Connect real. Los comandos se ejecutan con el Python del entorno virtual del proyecto.

## Requisitos

- PostgreSQL local disponible en loopback para las pruebas de integración que lo requieran.
- Python 3.14 y dependencias fijadas por backend/requirements.lock.
- Node y un navegador compatible para las comprobaciones del frontend.
- Fixtures sintéticos; no copiar datos personales a las pruebas.

## Escenarios de verificación

1. **Conexión exclusivamente local**: probar URLs de loopback válidas y URLs con hosts remotos rechazadas antes de llamar a pg8000. Simular ausencia/fallo de PostgreSQL y confirmar que no se intenta un destino alternativo ni se expone la cadena.
2. **Notas y comidas**: ejecutar contratos CRUD contra repositorios efímeros; comprobar usuario, fechas, límites de texto, momento y errores de recurso inexistente. Confirmar que no se registra el texto.
3. **Plan, peso y báscula**: comprobar operaciones API frente a los servicios/repositories; validar versiones, límites y transacciones sin escritura parcial.
4. **Dashboard**: levantar API con datos sintéticos, recorrer pestañas en escritorio y a 375 px y comparar con fixtures golden.
5. **Sincronización**: usar integración Garmin falsa; verificar que resultados se guardan en la base temporal, que los errores conservan datos previos y que no se envían comandos ni opciones arbitrarias desde HTTP.
6. **Snapshots offline**: generar fixtures desde servicios backend y comprobar que Cordova, Android y Connect IQ leen el formato esperado sin red ni acceso a base.
7. **Topología y documentación**: comprobar que la app backend no importa frontend/UI/apps; ningún Python de producto queda en la raíz; solo quedan fuera las herramientas y scripts expresamente asignados a sus áreas.
8. **Documentación local-only**: revisar configuración y documentación activa para que solo describan PostgreSQL local; las specs históricas cerradas no se reescriben.
9. **Privacidad**: buscar que no haya URL real, credenciales, payload de salud ni texto de notas en logs, fixtures, CI o artefactos versionados.

## Comprobaciones del proyecto

- Ejecutar backend unitarias, integración con PostgreSQL aislado y pruebas de contrato.
- Ejecutar frontend/tests y comprobaciones de ensamblado.
- Ejecutar comprobar.py ci, comprobar.py docs, comprobar.py reglas, comprobar.py topologia, comprobar.py coherencia, comprobar.py servidor y comprobar.py navegador según disponibilidad.
- Regenerar dashboard y snapshots sin sincronizar con Garmin real; revisar pestañas y consola en escritorio, 375 px y tema oscuro.
- Ejecutar las comprobaciones de Cordova, Android y Connect IQ solo con datos sintéticos o artefactos de prueba. Si falta SDK, navegador o base temporal, marcar omitida con motivo.

## Resultado esperado

Todas las comprobaciones obligatorias terminan OK. Cualquier prueba opcional que no se pueda ejecutar queda como omitida con su motivo, nunca como superada. El usuario real solo se usa tras aprobación del plan y cuando la comprobación necesite explícitamente una instalación local real.
