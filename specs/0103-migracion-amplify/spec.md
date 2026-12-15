# 0103 Migración a Amplify

Estado en curso. El 15/12/2026 el propietario autorizó la migración propuesta y la implementación por Codex solo para 0103.

El propietario debe consultar y editar su panel sin depender del PC, con acceso autenticado y sin recursos de pago. Mantener React, PostgreSQL y el contrato de docs/openapi-v1.json. Python sigue operativo hasta verificar la sustitución.

- Una sesión anónima o de otra cuenta no puede leer ni cambiar datos, incluso mediante la API de datos directa.
- Las 35 operaciones de 24 rutas deben conservar resultados, errores y efectos para los mismos datos sintéticos. Registrar aparte cualquier excepción aprobada.
- La sincronización debe recuperar la sesión sin intervención habitual, evitar duplicados y avisar si requiere autenticar de nuevo. Ninguna prueba escribe en Garmin real.
- La interpretación de PDF con Ollama permanece inicialmente en local. No retirar la versión local ni declarar paridad completa mientras falte esa función.
- Verificar plan Basic, tamaño con índices y margen de crecimiento antes de migrar datos. Si falta capacidad, detener la publicación y comunicar el límite.
