# 0105 — Prototipo Android con Capacitor

Estado: en curso, prueba aislada solicitada por el propietario el 16/12/2026. No mezclar con main.

Objetivo: generar una APK de prueba en GitHub Actions que abra el panel de producción de Amplify en Android, conservando el origen HTTPS y el login del propietario. No almacenar credenciales en la aplicación.

Criterios: compilar y verificar la firma debug; entregar el artefacto; posteriormente comprobar login y las doce pestañas en un dispositivo real. No se considera versión de distribución ni se modifica la infraestructura de producción. El uso de server.url es una limitación explícita de este prototipo; la adopción permanente requiere revisar la constitución y la spec 0095, así como autenticación, firma estable y seguridad.

Actualización 0.2.0: comprobar igualdad del árbol de producción con main antes de compilar y registrar el commit de referencia en el artefacto. El despliegue efectivo y la prueba en dispositivo siguen pendientes de verificación; no copiar la API ni almacenar sesiones en assets locales.
