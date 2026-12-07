# Guía de comprobación

1. Crear una configuración local no versionada con una cadena de conexión de prueba.
2. Levantar una base local con datos sintéticos.
3. Ejecutar la comprobación de conexión prevista por la implementación.
4. Confirmar el estado `conectada` y una lectura de prueba.
5. Repetir sin configuración, con formato inválido y con el servicio detenido.
6. Confirmar que cada error es claro y que ninguna salida contiene la cadena completa.
7. Ejecutar `..\\.venv\\Scripts\\python.exe comprobar.py specs` y `..\\.venv\\Scripts\\python.exe comprobar.py git` desde la raíz.
