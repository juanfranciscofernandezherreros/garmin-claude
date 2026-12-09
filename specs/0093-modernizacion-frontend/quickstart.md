# Guía rápida prevista para el frontend React

Este documento describe los comandos que la implementación dejará como interfaz de desarrollo y verificación. **Aún no se han creado ni validado**; se ajustarán a los scripts reales de `package.json` durante el bloque de infraestructura. Node.js solo será necesario para desarrollo, build y pruebas.

## Requisitos

- Windows 11 y PowerShell.
- Node.js 24 LTS y npm, fijados en la documentación/CI del proyecto.
- Entorno Python del proyecto (`.venv\Scripts\python.exe`).
- Datos sintéticos para pruebas. No exportar ni copiar datos reales a fixtures o capturas.

## Instalar dependencias

Desde la raíz del repositorio:

```powershell
Push-Location frontend
npm ci
Pop-Location
```

La instalación de producción/CI usa el `package-lock.json`; no requiere acceso a la base ni a Garmin.

## Desarrollo conectado

1. Abrir la aplicación con el lanzador mantenido del proyecto, que arranca FastAPI en `127.0.0.1:5182` y el frontend de desarrollo en `127.0.0.1:5180`.
2. Para desarrollo con hot reload, ejecutar el script documentado al cerrar la implementación (`npm run dev`, si se conserva el nombre previsto).
3. La API y Swagger permanecen en:

```text
http://127.0.0.1:5182/api/v1/
http://127.0.0.1:5182/api/v1/docs
```

FastAPI debe validar Host/Origin/cabecera como hoy. El frontend no inicia procesos Node permanentes en producción ni conecta a hosts externos.

## Compilar

Los nombres previstos para los scripts npm son:

```powershell
npm run typecheck
npm run lint
npm run format:check
npm run test
npm run build
npm run build:offline
```

La salida conectada se sirve como archivos estáticos. `build:offline` generará o preparará un HTML autocontenido que luego recibe el snapshot JSON emitido por el CLI backend. Ambos artefactos deben proceder de la misma aplicación React. El mecanismo final de empaquetado y los nombres de salida quedarán documentados al implementar.

## Regenerar dashboard offline

Usar el flujo oficial del backend, no ejecutar una sincronización con Garmin como parte de una compilación. El CLI generará el snapshot y el empaquetador integrará dicho JSON con los artefactos React locales. Para automatización y pruebas se usarán fixtures sintéticos. El nombre del comando y las opciones existentes se conservarán cuando sea técnicamente posible y se copiarán aquí tras verificar el comportamiento real.

La comprobación offline obligatoria debe abrir el HTML final con `file://`, sin API ni conexión a internet, verificar fecha del snapshot, gráficas/navegación, el mensaje «Requiere conexión» en la comparación de actividades y cero peticiones de red externas.

## Cordova y clientes nativos

- Cordova empaqueta el mismo HTML React autocontenido generado para la experiencia offline; no requiere Vite, Node ni red en ejecución.
- La app nativa Kotlin/Compose y Connect IQ conservan sus pipelines y snapshots. No se recompilan ni se modifican por defecto desde el build web.
- Antes de retirar cualquier fichero `ui/`, verificar sus imports y pruebas de consumidores nativos, de reloj y de snapshot.

## Verificación completa

Desde la raíz, usar las comprobaciones del repositorio registradas en `CLAUDE.md`, `comprobar.py` y el cierre de `tasks.md`, además de los comandos npm reales. La suite final incluirá TypeScript strict, lint, formato, Vitest/Testing Library, Playwright, accesibilidad, contrato OpenAPI, build y prueba offline. Registrar resultados en esta spec; marcar pruebas no ejecutadas como pendientes con su motivo.

## Problemas habituales

- **Fallo de instalación**: comprobar Node 24, npm y que `package-lock.json` corresponde a `package.json`; reproducir con `npm ci`.
- **Tipos OpenAPI desactualizados**: ejecutar el generador desde el OpenAPI producido por FastAPI y revisar cambios del contrato. No editar a mano el artefacto generado.
- **API no disponible**: revisar el estado del lanzador y el puerto `5182`; comunicar error de backend/base de datos sin exponer conexión ni datos sensibles.
- **Origen rechazado**: no ampliar CORS ni publicar FastAPI en la LAN; conservar los orígenes locales autorizados y corregir el origen de la SPA si procede.
- **HTML file:// vacío o con error de módulo**: validar el artefacto autocontenido y el formato de script clásico; no resolverlo con CDN, servidor embebido o import remoto.
- **Fixtures/capturas con datos reales**: detener el uso, retirar el artefacto no versionado del flujo de pruebas siguiendo la política de privacidad, y generar evidencia sintética.
