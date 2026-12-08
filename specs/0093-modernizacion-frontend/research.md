# Investigación técnica: modernización del frontend

**Spec**: 0093 — Modernización integral del frontend
**Fecha de consulta**: 2026-12-08
**Estado**: investigación para plan; el lockfile y la compatibilidad integrada se comprobarán en la primera fase de implementación.

## Preguntas y decisiones

| Tema | Hallazgo | Decisión |
|---|---|---|
| React | La página oficial de versiones identifica React 19.3 como estable a la fecha de consulta. La política oficial usa versionado SemVer. | React 19.x. No usar React canary. |
| TypeScript | La descarga oficial identifica TypeScript 7.0 estable y 7.1 beta. | Usar TypeScript 7.0 estable con `strict`; verificar compatibilidad de Vite, plugins, ESLint y tipos React en la primera instalación. No relajar strict para eludir incompatibilidades. |
| Vite | La documentación oficial de releases presenta Vite 8.4 como versión estable reciente. Los requisitos de Node deben alinearse con la versión elegida. | Vite 8.x si sus peers y el entorno de CI son compatibles; fijar parche en lockfile y validar Windows/CI. |
| Node.js | La tabla oficial de Node.js muestra Node 24 como LTS a 2026-12-08; Node 22 ya no está en soporte el 11-11-2026. Playwright documenta soporte para Node 22, 24 o 26. | Establecer Node 24 LTS en desarrollo y CI. Node se usa para build/pruebas, nunca en producción. Actualizar CI desde 22 si sigue configurado así. |
| Tailwind y shadcn/ui | Tailwind publica línea 4.3; la guía oficial de shadcn documenta compatibilidad con Tailwind 4 y React 19. shadcn aporta componentes copiables y modificables, no obliga a una capa runtime adicional. | Tailwind CSS 4.x y shadcn/ui; mantener componentes generados dentro del repo y revisar accesibilidad/estilos propios. Radix solo cuando la primitiva aporte valor. |
| TanStack Query | La documentación de Query 5 describe caché de servidor, deduplicación, cancelación mediante signal y mutaciones; la guía de migración establece React 18+ como mínimo. | TanStack Query 5.x como estado de servidor. No duplicar respuestas en store global. |
| OpenAPI | openapi-typescript 7.x genera tipos runtime-free desde OpenAPI 3.0/3.1 y recomienda Node 20+. openapi-fetch consume las rutas tipadas mediante Fetch API y declara soporte de TypeScript 4.7+, recomendado 5+. | `openapi-typescript` 7.x + `openapi-fetch` 0.x sobre `docs/openapi-v1.json` generado por FastAPI. No mantener DTOs manuales que repitan Pydantic. Node 24 satisface el mínimo documentado. |
| Router | React Router publica la línea 7.x con APIs estables en la documentación consultada. | React Router 7.x. La navegación del dashboard offline no dependerá de rewrites HTTP; comprobar hash/ruta bajo `file://`. |
| ECharts | La página oficial de cambios identifica Apache ECharts 6.1.0 como lanzamiento estable del 18-05-2026; ECharts admite carga modular. | Apache ECharts 6.x; importar únicamente charts, componentes y renderizador usados. Medir bundle y liberar `dispose()` al desmontar. |
| Vitest | El blog oficial anuncia Vitest 5.1 (02-11-2026). Vitest comparte el Vite instalado cuando es compatible. | Vitest 5.x con la versión de Vite elegida, comprobado con un smoke test antes de migrar páginas. |
| Playwright | Las notas oficiales muestran Playwright 1.65 estable; requisitos actuales incluyen Windows 11 y Node 24. | `@playwright/test` 1.65.x con browser build fijado por versión de paquete; CI instala el navegador correspondiente. |
| Zod y formularios | Zod 4 está estable, con releases oficiales 4.6.x; la petición condiciona formularios y esquemas a su necesidad. | Incorporar Zod 4 solo para validar forma de entrada sin replicar reglas de negocio. React Hook Form únicamente donde los formularios existentes justifiquen su gestión. |
| Testing de accesibilidad | Playwright permite ejecutar navegadores reales; axe-core ofrece comprobaciones automatizables, que no sustituyen teclado, foco, contraste o equivalentes textuales manuales. | Añadir `@axe-core/playwright`/axe-core como herramienta de pruebas si la verificación de CI lo confirma compatible; documentar revisión manual. |
| HTML `file://` y chunks | La guía de build de Vite genera recursos/chunks y advierte que los imports dinámicos siguen cargándose como módulos. Un HTML local no debe depender de fetch/CORS de módulos, servidor, rutas reescritas ni CDN. La opción de build de una sola página tiene que verificarse en el navegador, no inferirse. | Generar variante autocontenida con script clásico embebido y CSS inline, sin imports dinámicos externos, más snapshot JSON serializado con escape seguro. Reutiliza el mismo código React y componentes que el build conectado. No usar un plugin hasta probar que una herramienta interna de empaquetado no basta. |
| ETag y 304 | La respuesta 304 no contiene cuerpo JSON que `openapi-fetch` pueda parsear como respuesta 200; Query tampoco convierte automáticamente un 304 en el cuerpo previo. | Middleware/adaptador de cliente conserva JSON + ETag por recurso, añade `If-None-Match` y traduce 304 a respuesta de datos válida solo si hay caché coincidente. 304 sin caché se reintenta sin validador o se informa como error de protocolo. Probar este comportamiento por integración. |
| Persistencia offline | El snapshot ya lo produce el backend y los clientes consumen sus artefactos; IndexedDB/SW no se necesitan para el objetivo de abrir HTML local y pueden ser incompatibles con `file://`/Cordova. | No añadir IndexedDB ni Service Worker salvo necesidad demostrada y aprobada. Snapshot de backend, presentación común en React y escrituras deshabilitadas offline. |

## Arquitectura resultante

```mermaid
flowchart LR
  API[FastAPI v1 + Pydantic] --> SPEC[OpenAPI local generado]
  SPEC --> GEN[openapi-typescript]
  GEN --> CLIENT[openapi-fetch + adaptador ETag]
  CLIENT --> QUERY[TanStack Query]
  QUERY --> UI[React: funcionalidades y componentes]
  SNAP[Snapshot JSON de backend] --> OFF[Proveedor offline]
  OFF --> UI
  UI --> WEB[Build estático conectado]
  UI --> HTML[HTML autocontenido file://]
  HTML --> CORDOVA[Cordova]
```

El dominio, los cálculos de entrenamiento y las decisiones deportivas permanecen en FastAPI. El frontend puede ordenar y filtrar para presentación, dar formato regional y seleccionar rangos de una gráfica. La comparación offline de actividades debe conservar el resultado actual usando los datos de snapshot ya disponibles; si el backend/snapshot no aporta campos necesarios, no se reconstruirá lógica de negocio en React: se documentará la brecha contractual y se pedirá aprobación.

## Riesgos de compatibilidad que requieren prueba

1. TypeScript 7.0 es reciente respecto de parsers/plugins de terceros; validar ESLint, tipos de React, Vite y Vitest de forma conjunta antes de adoptar. Mantener el modo strict requerido.
2. Node 24 sustituye la línea 22 que pudo tener el CI actual; revisar acciones, scripts Windows, herramientas Python y Playwright en la matriz existente.
3. ECharts, React y todas las pantallas pueden producir un HTML offline pesado. Medir tamaño, parseo, primer render y memoria con el fixture máximo representativo antes de fijar presupuesto.
4. El comportamiento de rutas, script clásico y recursos inline difiere del build SPA normal. Validar HTML final mediante `file://` en Edge/Chrome y Cordova real/emulado según la infraestructura existente.
5. El modo conectado y offline deben inyectar configuración/datos con límites de confianza claros. El JSON incrustado se codifica de forma segura; no se renderiza contenido de artículo con HTML sin sanitización.

## Fuentes oficiales consultadas

- React versions: https://react.dev/versions
- React 19.3 release: https://react.dev/blog/2026/09/09/react-19-3
- React versioning policy: https://react.dev/community/versioning-policy
- Vite releases: https://vite.dev/releases
- Vite production build: https://vite.dev/guide/build
- Vite build options: https://vite.dev/config/build-options.html
- TypeScript downloads: https://www.typescriptlang.org/download/
- Tailwind CSS blog: https://tailwindcss.com/blog
- shadcn Tailwind v4: https://ui.shadcn.com/docs/tailwind-v4
- TanStack Query v5: https://tanstack.com/query/v5
- TanStack Query migration v5: https://tanstack.com/query/latest/docs/framework/react/guides/migrating-to-v5
- OpenAPI TypeScript introduction: https://openapi-ts.dev/introduction
- openapi-fetch: https://openapi-ts.dev/openapi-fetch/
- React Router changelog: https://reactrouter.com/start/changelog
- ECharts changelog: https://echarts.apache.org/en/changelog.html
- Vitest blog/releases: https://vitest.dev/blog
- Playwright release notes: https://playwright.dev/docs/release-notes
- Playwright installation/system requirements: https://playwright.dev/docs/intro
- Node.js supported releases: https://nodejs.org/en/about/previous-releases
- Zod releases: https://github.com/colinhacks/zod/releases

Las versiones listadas son líneas estables/compatibles a la fecha de consulta, no los parches definitivos del lockfile. Las versiones exactas se capturarán en `package-lock.json` y se comprobarán con `npm ci`; el plan no afirma haber ejecutado esas instalaciones ni sus tests.
