# 0105 — Prototipo Android con Capacitor

Estado: en curso, prueba aislada solicitada por el propietario el 16/12/2026. No mezclar con main.

Objetivo: generar una APK de prueba en GitHub Actions que abra el panel de producción de Amplify en Android, conservando el origen HTTPS y el login del propietario. No almacenar credenciales en la aplicación.

Criterios: compilar y verificar la firma debug; entregar el artefacto; posteriormente comprobar login y las doce pestañas en un dispositivo real. No se considera versión de distribución ni se modifica la infraestructura de producción. El uso de server.url es una limitación explícita de este prototipo; la adopción permanente requiere revisar la constitución y la spec 0095, así como autenticación, firma estable y seguridad.

Actualización 0.2.0: comprobar igualdad del árbol de producción con main antes de compilar y registrar el commit de referencia en el artefacto. El despliegue efectivo y la prueba en dispositivo siguen pendientes de verificación; no copiar la API ni almacenar sesiones en assets locales.

## Ampliación solicitada por el propietario — 16/12/2026

El propietario solicita incorporar iOS igual que Android y mantener ambos mecanismos de generación en main. Se amplía el prototipo compartido de Capacitor sin duplicar interfaz, API ni datos. Se conserva la decisión de no crear otro backend, no activar servicios de pago y no guardar certificados ni claves en Git. No se da por aprobado un plan de distribución pública ni se considera resuelto el fallo de autenticación Android.

- FR-01: añadir iOS/iPadOS con Capacitor 8 y el mismo origen HTTPS, sin excepciones TLS.
- FR-02: compilar con Xcode 26+ en GitHub Actions; generar y comprobar un paquete IPA sin firma y su SHA-256, claramente marcado como no instalable.
- FR-03: preparar ambos workflows para main y ejecución manual, evitando compilar de nuevo por cambios que solo afecten a la web remota.
- FR-04: no incorporar credenciales Apple ni activar TestFlight o App Store sin configuración y autorización específicas.
- SC-01: builds Android e iOS en verde; ficheros de aplicación y sumas de comprobación presentes.
- SC-02: la web y el backend no cambian; los dispositivos deben conservar la sesión y las doce pestañas (pendiente de pruebas reales).
- SC-03: revisión de la constitución, documentación, CI general e integración por PR. El estado continúa en curso hasta cumplir las puertas de integración.

Enmienda propuesta al principio VI, pendiente de formalización: permitir exclusivamente contenedores Capacitor conectados a la misma interfaz React y API HTTPS, sin datos offline ni lógica de negocio duplicada. Mantener la retirada de las otras aplicaciones antiguas y sus guardas. La compilación sin firma no equivale a distribución ni a funcionamiento validado.
