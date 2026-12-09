# Investigación: Rediseño visual premium de Garmin-Claude

**Fecha**: 2026-12-09
**Spec**: [spec.md](spec.md)
**Plan**: [plan.md](plan.md)

## Decisiones

### Mantener la arquitectura de la spec 0093

**Decisión**: cambiar la presentación dentro del frontend React existente y no crear otra interfaz, API ni servicio.

**Motivo**: `frontend/package.json`, `frontend/src/` y `specs/0093-modernizacion-frontend/` confirman que React, TypeScript strict, Vite, Tailwind, Radix, Lucide, ECharts, TanStack Query, React Router, OpenAPI, Vitest y Playwright ya forman parte del producto.

**Alternativas descartadas**: Vanilla, Next.js, otra biblioteca de componentes, servicio remoto o dependencia visual redundante. Contradicen la spec aprobada o no son necesarias.

### No cambiar contratos ni datos

**Decisión**: reutilizar `Vistas` y el snapshot oficial existentes. El esquema `Vistas` expone `forma.vo2`, `forma.estado.filas` con cargas aguda/crónica y `salud.recuperacion` con sueño, VFC y Body Battery. La recuperación la prepara el backend. React reorganiza y presenta estos campos; no calcula valores nuevos.

**Motivo**: se verificaron los DTOs en `backend/app/schemas/formas.py`, el snapshot en `backend/app/services/snapshot_service.py`, la recuperación en `frontend/src/features/hoy/Recuperacion.tsx` y las cargas en `backend/app/domain/calculations/forma_datos.py`.

**Alternativas descartadas**: calcular métricas en el frontend, inventar series o ampliar API/esquema sin una brecha aprobada.

### Reutilizar estilos y componentes existentes

**Decisión**: ampliar `frontend/src/styles/tokens.css` y `theme.css`; reutilizar los componentes de layout, comunes, gráficos y páginas existentes. La fuente Inter se servirá localmente y su licencia acompañará al recurso.

**Motivo**: los tokens actuales ya son la fuente común de colores y temas; `MetricCard`, `Card`, `EChart`, los componentes comunes y las diez páginas permiten rediseñar sin reestructurar el proyecto. No se encontraron archivos de fuente Inter ni un paquete de fuente instalado en `frontend/`.

**Alternativas descartadas**: añadir otra biblioteca de diseño, iconos o gráficas; usar fuentes remotas o depender del CDN oficial de Inter.

### Inter y distribución local

**Decisión**: elegir un lanzamiento versionado del proyecto oficial Inter, guardar la fuente y el archivo de licencia junto al frontend, y verificar que el CSS conectado la sirve localmente y que el HTML offline la incrusta sin solicitudes de red.

**Motivo**: el repositorio oficial describe Inter como fuente variable con números tabulares y declara licencia SIL Open Font License 1.1; `LICENSE.txt` es parte del repositorio. La especificación requiere licencia incluida y uso offline. La implementación fijará versión y copiará la licencia completa.

**Fuentes consultadas**: [repositorio oficial Inter](https://github.com/rsms/inter) y [licencia OFL 1.1](https://github.com/rsms/inter/blob/master/LICENSE.txt).

**Alternativas descartadas**: CDN o Google Fonts, que impedirían el funcionamiento offline; incluir binarios sin su licencia.

### Capturas y rendimiento

**Decisión**: adaptar los harnesses de `frontend/tests/visual/` y `frontend/tests/performance/` a la SPA React; guardar las capturas de evidencia 0094 bajo `specs/0094-diseno-premium/`, sin sustituir el PNG original ni sobrescribir las referencias existentes de 0093.

**Motivo**: los harnesses existentes usan selectores de la interfaz anterior y cubren 375, 768 y 1280 px; la spec 0094 exige ocho tamaños, 2 temas, estados, vistas secundarias y dos capturas de escritorio para comparar Hoy. El benchmark 0093 registra cinco ejecuciones y condiciones de CPU/viewport; su último resultado es la referencia de `main` aceptada por el propietario.

**Alternativas descartadas**: sustituir la referencia canónica por una captura nueva o usar solo similitud de píxeles para decidir fidelidad.

### Clientes nativos intactos

**Decisión**: no editar Android, Connect IQ, proyectos Cordova nativos ni otros clientes. La excepción limitada al principio VI, aprobada dentro de la spec, deberá reflejarse en la constitución y en la regla de interfaz antes de programar. Se conservan las tarjetas, los datos y las capacidades existentes.

**Motivo**: el propietario delimitó expresamente los cambios de producto al frontend. `comprobar.py android` verifica paridad semántica de títulos/tarjetas, no similitud estética; se preservarán identidades semánticas para no romperla.

**Alternativas descartadas**: cambiar Kotlin, Connect IQ, `android/paridad.json` o los proyectos nativos, que están fuera del alcance aprobado.

## Incógnitas cerradas

- ¿Hace falta nuevo modelo o contrato? No; los datos que la referencia puede mostrar ya están en `Vistas` y en el snapshot.
- ¿Hace falta instalar otro framework visual? No; el stack existente cubre estilos, componentes, iconos, gráficos, pruebas y empaquetado.
- ¿Puede Inter depender de una URL externa? No; se fija una copia local con licencia.
- ¿Se cambia Android o Connect IQ? No; la excepción constitucional aprobada restringe la implementación de producto al frontend.

## Mapeo de la referencia de Hoy a los datos reales (T006)

| Elemento de la referencia | Origen en `Vistas` | Cómo se pinta | Hueco documentado |
|---|---|---|---|
| VO₂ máx, tendencia y línea | `forma.vo2` (valor, `tresMeses`, `serie`) | Cifra, variación en 3 meses y línea de la serie | La referencia muestra 7 días; el dato llega a 3 meses |
| VFC nocturna | `salud.recuperacion.vfc` y `forma.salud30` | Cifra, diferencia con la media de 7 días y línea de 30 días | — |
| Body Battery | `salud.recuperacion.bb` | Valor y mínimo | No hay serie: sin línea |
| Carga aguda | `forma.estado.filas` («Carga reciente (aguda)») | Valor y razón reciente/habitual | No hay serie ni porcentaje de variación: sin línea ni flecha |
| Recuperación | `salud.recuperacion` (estado y título) | Estado en texto y aro decorativo | No hay porcentaje: el aro no muestra cifra |
| Sueño | `salud.recuperacion.sueno` y `forma.salud30` | Horas, puntuación y barras de 14 días | La referencia usa «Buena» textual; se escribe la puntuación /100 |
| Entrenamiento de hoy | `agenda[].titulo/macro/km/pasos` y `salud.recuperacion` | Título, fase, km, kcal, pasos y recomendación | Zona, ritmo y duración no llegan como campos: no se muestran. «Marcar como realizado» no existe (no hay escritura de sesiones) |
| Semana actual | `agenda` y `kmSemanas` | Siete días con icono y km; planificado, realizado y % | No hay «semana x de y» de bloque, solo el número de semana |
| Evolución de la forma | `forma.series` | FC media y eficiencia | No existen las series de carga aguda, crónica y forma |
| Próxima competición | `carreras` | Nombre, fecha, distancia y días | No hay objetivo por carrera ni progreso de semanas del plan |
| Ajustes, usuario, «BD: PostgreSQL» | — | No se muestran | No hay pantalla de ajustes ni usuario; se evita enseñar la base |

Ningún hueco se rellena con datos inventados: se omite el elemento o se dice «Sin datos».
