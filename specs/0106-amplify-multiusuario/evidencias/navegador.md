# T059 · Revisión en el navegador (fixtures)

2026-12-17 · Claude Code · Chrome del sistema con Playwright (`PLAYWRIGHT_CHANNEL=chrome`), servidor de fixtures
(`frontend/tests/e2e/servidor.cjs`, con `/nueva/` como cuenta recién creada) y `next start` con un proveedor falso
para la entrada. Datos inventados.

| Qué | Dónde | Resultado |
|---|---|---|
| Las 12 pestañas del panel con datos, escritorio y 375 px, consola, scroll horizontal, axe | E2E existentes (`full-regression`, `layout`, `accesibilidad`, `tema`…) | OK (64 en total con los nuevos) |
| Cuenta nueva: «Crea tu planificación», sin cifras ni Garmin, borrador, publicación rechazada | `multiusuario.spec.ts`, 1280 y 375 px | OK |
| Tema claro y oscuro en Hoy (cuenta nueva) y Mi cuenta, axe sin violaciones | `multiusuario.spec.ts` | OK |
| Mi cuenta: perfil, permiso de salud, exportación con reautenticación (descarga en el dispositivo), confirmación de borrado | `cuenta.spec.ts`, 1280 y 375 px | OK |
| Entrada: modos, foco, etiquetas, errores genéricos, 375 px, cookie falsa no abre el panel | `auth.spec.ts` (`npm run test:e2e:auth`) | 7 OK |
| Almacenamiento del navegador | Todas las anteriores | Solo `theme` en `localStorage`; nada en `sessionStorage` |
| Teclado | Entrada (foco al cambiar de modo), panel (E2E de accesibilidad existentes) | OK |

Limitaciones: Chrome en Linux (no Edge ni Windows); la entrada mantiene el fondo oscuro fijo del layout de Amplify
(no tiene tema claro, como antes). No se ha construido ni probado el cliente móvil de 0105 (fuera de 0106): usa el
mismo servicio HTTPS y los mismos contratos.
