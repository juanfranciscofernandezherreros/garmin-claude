# Mapa del sistema Garmin-Claude

Reconocimiento estático del repositorio en `origin/main` (commit `961e8fa`), 14/12/2026. No se ha ejecutado el producto para elaborarlo ni se han leído datos de la base. Cómo leer las citas: `[fichero:línea]` o `[fichero:inicio-fin]`; **B/** = `backend/app/`, **F/** = `frontend/src/`. En «Sale a», `(Ln)` es la línea del propio fichero que importa; en «Entra desde», `fichero:línea` es la línea del otro fichero que lo importa.

**Criticidad.** Alta: escribe en Garmin, la base o el plan, protege datos, o su fallo deja sin servicio el panel. Media: calcula o muestra algo que el usuario usa para decidir; el fallo es parcial. Baja: presentación auxiliar, referencia o herramienta puntual. Es un juicio de quien redacta, apoyado en la evidencia citada.

**Límites.** Las dependencias salen de los `import`; las de ejecución (HTTP, subprocesos, tablas) van en el diagrama. Los ficheros generados o de terceros no se describen: Swagger [B/api/app.py:19], tipos generados [frontend/package.json:58], `docs/ingenieria-inversa.html` [docs/generar.py:1].

## 1. Qué es

Panel personal de entrenamiento: descarga Garmin Connect a un PostgreSQL local y lo enseña en una web para preparar una media maratón [CLAUDE.md:6]. Reglas de producto en la constitución [.specify/memory/constitution.md:22].

## 2. Diagrama de dependencias

```text
  Usuario
    │ doble clic (1)
    ▼
  Abrir dashboard.bat ──▶ cli/servidor_local.py ──(2)──▶ frontend/montaje.py ──▶ frontend/dist
                                  │ (3)                          frontend/serve.py :5180
                                  ▼                                     │ sirve
                          uvicorn app.main :5182  ◀──(4) HTTP ── Web React (F/data/connected.ts)
                                  │
              api/v1/* ──(5)──▶ services/* ──▶ domain/* (cálculos puros)
                                  │    │
                                  │    └──▶ integrations/* ──▶ Garmin Connect · Ollama local (6)
                                  ▼
                            repositories/* ──(7)──▶ PostgreSQL local, esquema garmin (db/schema.sql)
                                  ▲
  Botón «Sincronizar» ──▶ services/sync_launcher ──▶ integrations/sync_runner ──(8)──▶ cli/garmin_sync.py
                                                                                     cli/garmin_details.py
  ui/*.js (referencia) ──▶ pruebas de equivalencia y repositories/plan_codigo.py (9)
```

1. `Abrir dashboard.bat` llama a `servidor_local.py` [Abrir dashboard.bat:7].
2. Compila la web [B/cli/servidor_local.py:6] y la sirve [B/cli/servidor_local.py:6].
3. Arranca la API con uvicorn [B/cli/servidor_local.py:29].
4. La web llama a la API local con cabecera propia [F/api/client.ts:7] [F/api/client.ts:1].
5. `main.py` conecta los servicios y monta las rutas [B/main.py:84] [B/main.py:145].
6. Garmin Connect [B/integrations/garmin_client.py:7] e IA local [B/integrations/ollama_local.py:12].
7. Solo se admite una base en loopback [B/repositories/connection.py:17].
8. La sincronización lanza siempre esos dos programas [B/integrations/sync_runner.py:9].
9. La validación del plan lee `ui/plan.js` [B/repositories/plan_codigo.py:3] desde [B/repositories/training_plan.py:69].

### Tablas y quién las usa

| Tabla (schema.sql) | Ficheros del backend que la nombran |
|---|---|
| `users` :11 | B/cli/copia.py:111, B/cli/datos.py:58, B/repositories/connection.py:201 |
| `roles` :16 | B/cli/datos.py:59 |
| `users_roles` :20 | B/cli/datos.py:58 |
| `actividades` :28 | B/repositories/garmin_data.py:77 |
| `diario` :38 | B/repositories/garmin_data.py:70 |
| `pesos` :44 | B/repositories/garmin_data.py:115, B/repositories/peso.py:8 |
| `bascula` :51 | B/repositories/garmin_data.py:144 |
| `metricas` :72 | B/repositories/garmin_data.py:102 |
| `cargas` :78 | B/repositories/garmin_data.py:165, B/repositories/huella.py:12 |
| `notas` :85 | B/repositories/notas.py:21 |
| `comidas` :95 | B/repositories/comidas.py:21 |
| `seguimiento` :107 | B/repositories/seguimiento.py:17 |
| `importaciones_pdf` :118 | B/repositories/entrenamientos_pdf.py:43 |
| `sesiones_pdf` :129 | B/repositories/entrenamientos_pdf.py:67 |
| `publicaciones_pdf` :148 | B/repositories/entrenamientos_pdf.py:45 |
| `plan` :165 | B/cli/plan.py:1, B/repositories/training_plan.py:13 |
| `plan_historial` :172 | B/cli/plan.py:11 |
| `plan_sesiones` :200 | B/repositories/entrenamientos_pdf.py:41, B/repositories/huella.py:13, B/repositories/plan_garmin.py:40, B/repositories/training_plan.py:37, B/services/recalculo_service.py:61 |

## 3. Tecnologías y versiones

| Tecnología | Versión | Evidencia |
|---|---|---|
| Python | >=3.14,<3.15 | [backend/pyproject.toml:6], CI [.github/workflows/ci.yml:35] |
| Node | >=24 | [frontend/package.json:7] , [frontend/.nvmrc:1] |
| PostgreSQL (binarios que se buscan) | 19 | [B/cli/copia.py:27], [backend/tests/integration/pg_efimero.py:22] |
| Spec Kit | 1.4.6 | [CLAUDE.md:20] |
| Modelo de IA local por defecto | qwen3.5:4b | [B/integrations/ollama_local.py:13] |
| GitHub Action actions/checkout | v5 | [.github/workflows/ci.yml:27] |
| GitHub Action actions/setup-python | v6 | [.github/workflows/ci.yml:33] |
| GitHub Action actions/setup-node | v5 | [.github/workflows/ci.yml:38] |

### Python (bloqueo con huellas)

| Paquete | Versión | Evidencia |
|---|---|---|
| annotated-doc | 0.0.7 | [backend/requirements.lock:3] |
| annotated-types | 0.8.0 | [backend/requirements.lock:7] |
| anyio | 4.16.0 | [backend/requirements.lock:11] |
| asn1crypto | 1.5.1 | [backend/requirements.lock:17] |
| certifi | 2026.11.20 | [backend/requirements.lock:21] |
| cffi | 2.1.1 | [backend/requirements.lock:27] |
| charset-normalizer | 3.5.3 | [backend/requirements.lock:129] |
| click | 8.5.1 | [backend/requirements.lock:303] |
| curl-cffi | 0.17.0 | [backend/requirements.lock:307] |
| fastapi | 0.165.2 | [backend/requirements.lock:340] |
| garminconnect | 0.3.20 | [backend/requirements.lock:344] |
| h11 | 0.16.0 | [backend/requirements.lock:348] |
| idna | 3.21 | [backend/requirements.lock:352] |
| opentelemetry-api | 1.46.1 | [backend/requirements.lock:358] |
| pg8000 | 1.31.6 | [backend/requirements.lock:362] |
| pycparser | 3.12 | [backend/requirements.lock:368] |
| pydantic | 2.14.3 | [backend/requirements.lock:372] |
| pydantic-core | 2.50.4 | [backend/requirements.lock:379] |
| pypdf | 7.3.1 | [backend/requirements.lock:521] |
| python-dateutil | 4.0.0 | [backend/requirements.lock:525] |
| requests | 2.34.2 | [backend/requirements.lock:529] |
| scramp | 1.5.0 | [backend/requirements.lock:533] |
| starlette | 1.10.0 | [backend/requirements.lock:537] |
| typing-extensions | 4.16.0 | [backend/requirements.lock:541] |
| typing-inspection | 0.4.5 | [backend/requirements.lock:551] |
| tzdata | 2026.6 | [backend/requirements.lock:557] |
| ua-generator | 2.1.9 | [backend/requirements.lock:563] |
| urllib3 | 2.8.0 | [backend/requirements.lock:569] |
| uvicorn | 0.56.0 | [backend/requirements.lock:573] |
| coverage (solo desarrollo) | 7.18.0 | [backend/requirements-dev.txt:3] |
| hypothesis (solo desarrollo) | 6.173.2 | [backend/requirements-dev.txt:4] |
| sortedcontainers (solo desarrollo) | 2.4.0 | [backend/requirements-dev.txt:5] |

Rangos declarados: [backend/pyproject.toml:7].

### Web (declarado en package.json y resuelto en package-lock.json)

| Paquete | Declarado | Resuelto | Uso | Evidencia |
|---|---|---|---|---|
| @radix-ui/react-dialog | ^1.3.4 | 1.3.4 | producto | [frontend/package.json:10] [frontend/package-lock.json:700] |
| @radix-ui/react-slot | ^1.5.3 | 1.5.3 | producto | [frontend/package.json:11] [frontend/package-lock.json:891] |
| @tanstack/react-query | ^5.108.7 | 5.108.7 | producto | [frontend/package.json:12] [frontend/package-lock.json:1740] |
| class-variance-authority | ^0.7.1 | 0.7.1 | producto | [frontend/package.json:13] [frontend/package-lock.json:2516] |
| clsx | ^2.1.1 | 2.1.1 | producto | [frontend/package.json:14] [frontend/package-lock.json:2528] |
| echarts | ^6.1.0 | 6.1.0 | producto | [frontend/package.json:15] [frontend/package-lock.json:2672] |
| lucide-react | ^1.89.0 | 1.89.0 | producto | [frontend/package.json:16] [frontend/package-lock.json:3735] |
| openapi-fetch | ^0.17.0 | 0.17.0 | producto | [frontend/package.json:17] [frontend/package-lock.json:3872] |
| react | ^19.3.1 | 19.3.1 | producto | [frontend/package.json:18] [frontend/package-lock.json:4207] |
| react-dom | ^19.3.1 | 19.3.1 | producto | [frontend/package.json:19] [frontend/package-lock.json:4216] |
| react-router | ^7.18.7 | 7.18.7 | producto | [frontend/package.json:20] [frontend/package-lock.json:4282] |
| tailwind-merge | ^3.7.3 | 3.7.3 | producto | [frontend/package.json:21] [frontend/package-lock.json:4477] |
| @axe-core/playwright | ^4.14.1 | 4.14.1 | desarrollo | [frontend/package.json:24] [frontend/package-lock.json:61] |
| @eslint/js | ^10.0.1 | 10.0.1 | desarrollo | [frontend/package.json:25] [frontend/package-lock.json:434] |
| @playwright/test | 1.65 | 1.65.2 | desarrollo | [frontend/package.json:26] [frontend/package-lock.json:654] |
| @tailwindcss/vite | ^4.3.5 | 4.3.5 | desarrollo | [frontend/package.json:27] [frontend/package-lock.json:1715] |
| @testing-library/dom | ^10.4.2 | 10.4.2 | desarrollo | [frontend/package.json:28] [frontend/package-lock.json:1762] |
| @testing-library/jest-dom | ^8.0.0 | 8.0.0 | desarrollo | [frontend/package.json:29] [frontend/package-lock.json:1782] |
| @testing-library/react | ^16.3.3 | 16.3.3 | desarrollo | [frontend/package.json:30] [frontend/package-lock.json:1818] |
| @testing-library/user-event | ^14.6.14 | 14.6.14 | desarrollo | [frontend/package.json:31] [frontend/package-lock.json:1846] |
| @types/node | ^24.19.4 | 24.19.4 | desarrollo | [frontend/package.json:32] [frontend/package-lock.json:1906] |
| @types/react | ^19.3.3 | 19.3.3 | desarrollo | [frontend/package.json:33] [frontend/package-lock.json:1916] |
| @types/react-dom | ^19.3.0 | 19.3.0 | desarrollo | [frontend/package.json:34] [frontend/package-lock.json:1926] |
| @vitejs/plugin-react | ^6.3.1 | 6.3.1 | desarrollo | [frontend/package.json:35] [frontend/package-lock.json:2185] |
| eslint | ^10.16.0 | 10.16.0 | desarrollo | [frontend/package.json:36] [frontend/package-lock.json:2746] |
| eslint-plugin-react-hooks | ^7.1.1 | 7.1.1 | desarrollo | [frontend/package.json:37] [frontend/package-lock.json:2805] |
| globals | ^17.15.0 | 17.15.0 | desarrollo | [frontend/package.json:38] [frontend/package-lock.json:3073] |
| jsdom | ^31.0.1 | 31.0.1 | desarrollo | [frontend/package.json:39] [frontend/package-lock.json:3324] |
| openapi-typescript | ^7.13.0 | 7.13.0 | desarrollo | [frontend/package.json:40] [frontend/package-lock.json:3881] |
| prettier | ^3.10.2 | 3.10.2 | desarrollo | [frontend/package.json:41] [frontend/package-lock.json:4133] |
| tailwindcss | ^4.3.5 | 4.3.5 | desarrollo | [frontend/package.json:42] [frontend/package-lock.json:4487] |
| typescript | 5.9 | 5.9.3 | desarrollo | [frontend/package.json:43] [frontend/package-lock.json:4636] |
| typescript-eslint | ^8.75.0 | 8.75.0 | desarrollo | [frontend/package.json:44] [frontend/package-lock.json:4650] |
| vite | ^8.4.2 | 8.4.2 | desarrollo | [frontend/package.json:45] [frontend/package-lock.json:4782] |
| vitest | ^5.1.2 | 5.1.2 | desarrollo | [frontend/package.json:46] [frontend/package-lock.json:4861] |

## 4. Módulos y ficheros

Los `__init__.py` solo marcan paquetes y no se listan.

### 4.1 Arranque y API (backend)

#### `B/api/app.py` · Baja
Publica la documentación de la API (OpenAPI y Swagger local). [B/api/app.py:1-6]  
*Criticidad:* Solo documentación.  
*Sale a:* B/config/settings.py (L14), B/schemas/errors.py (L15), B/schemas/formas.py (L16) · *librerías:* fastapi (L9), pydantic (L12)  
*Entra desde:* B/api/router.py:4, B/api/v1/bascula.py:4, B/api/v1/comidas.py:6, B/api/v1/entrenamientos_pdf.py:11, B/api/v1/notas.py:6, B/api/v1/peso.py:4, B/api/v1/plan.py:6, B/api/v1/plan_garmin.py:6, B/api/v1/vistas.py:6, B/main.py:14

#### `B/api/errors.py` · Media
Da forma a los errores que ve la web. [B/api/errors.py:1]  
*Criticidad:* Afecta a los mensajes, no a los datos.  
*Sale a:* B/schemas/errors.py (L2) · *librerías:* fastapi (L21)  
*Entra desde:* B/api/security.py:2, B/api/v1/entrenamientos_pdf.py:12, B/api/v1/vistas.py:7, B/main.py:15 · *pruebas:* 1 (p. ej. backend/tests/unit/test_errors.py:4)

#### `B/api/router.py` · Alta
Reúne todas las rutas /api/v1. [B/api/router.py:1]  
*Criticidad:* Una ruta ausente deja una pestaña sin datos.  
*Sale a:* B/api/app.py (L4), B/api/v1/bascula.py (L5), B/api/v1/comidas.py (L5), B/api/v1/dashboard.py (L5), B/api/v1/entrenamientos_pdf.py (L5), B/api/v1/notas.py (L5), B/api/v1/peso.py (L5), B/api/v1/plan.py (L5), B/api/v1/plan_garmin.py (L5), B/api/v1/recalculo.py (L5), B/api/v1/seguimiento.py (L5), B/api/v1/sync.py (L5), B/api/v1/vistas.py (L5) · *librerías:* fastapi (L2)  
*Entra desde:* B/main.py:16

#### `B/api/security.py` · Alta
Rechaza peticiones que no vengan de este ordenador y de la propia web. [B/api/security.py:1]  
*Criticidad:* Defensa de datos de salud.  
*Sale a:* B/api/errors.py (L2), B/config/settings.py (L3)  
*Entra desde:* B/main.py:17 · *pruebas:* 1 (p. ej. backend/tests/unit/test_errors.py:5)

#### `B/api/v1/bascula.py` · Baja
Puerta para leer, apuntar y borrar mediciones de báscula. [B/api/v1/bascula.py:1]  
*Criticidad:* La web no la llama; la báscula se apunta por consola.  
*Sale a:* B/api/app.py (L4), B/schemas/bascula.py (L5), B/schemas/peso.py (L6) · *librerías:* fastapi (L2)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/comidas.py` · Media
Puerta de la agenda de comidas. [B/api/v1/comidas.py:1]  
*Criticidad:* Escribe datos del usuario.  
*Sale a:* B/api/app.py (L6), B/schemas/apuntes.py (L7) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/dashboard.py` · Media
Estado, salud del servicio y datos completos del panel. [B/api/v1/dashboard.py:1]  
*Criticidad:* La web solo usa el estado.  
*Sale a:* B/schemas/dashboard.py (L6) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/entrenamientos_pdf.py` · Alta
Puerta para leer el PDF del mes y crear sesiones en Garmin. [B/api/v1/entrenamientos_pdf.py:1-4]  
*Criticidad:* Escribe en la cuenta de Garmin.  
*Sale a:* B/api/app.py (L11), B/api/errors.py (L12), B/config/settings.py (L13), B/integrations/ollama_local.py (L14), B/schemas/entrenamientos_pdf.py (L15), B/services/importador_pdf_entrenamientos.py (L17), B/services/publicacion_entrenamiento.py (L18) · *librerías:* fastapi (L8)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/notas.py` · Media
Puerta de las notas. [B/api/v1/notas.py:1]  
*Criticidad:* Escribe datos del usuario.  
*Sale a:* B/api/app.py (L6), B/schemas/apuntes.py (L7) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/peso.py` · Baja
Puerta de los pesajes a mano. [B/api/v1/peso.py:1]  
*Criticidad:* La web no la llama.  
*Sale a:* B/api/app.py (L4), B/schemas/peso.py (L5) · *librerías:* fastapi (L2)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/plan.py` · Media
Puerta para leer y cambiar el plan con control de versión. [B/api/v1/plan.py:1]  
*Criticidad:* Cambia el plan, pero la web no la llama.  
*Sale a:* B/api/app.py (L6), B/domain/plan_formato.py (L7), B/schemas/plan.py (L8) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/plan_garmin.py` · Alta
Botón «Sincronizar» de Plan: trae el calendario de Garmin. [B/api/v1/plan_garmin.py:1]  
*Criticidad:* Modifica el plan guardado.  
*Sale a:* B/api/app.py (L6), B/schemas/plan_garmin.py (L7) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/recalculo.py` · Alta
Propone y aplica el recálculo de dos semanas. [B/api/v1/recalculo.py:1]  
*Criticidad:* Al aplicar cambia plan y Garmin.  
*Sale a:* B/schemas/recalculo.py (L4) · *librerías:* fastapi (L2)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/seguimiento.py` · Media
Puerta del registro diario. [B/api/v1/seguimiento.py:1]  
*Criticidad:* Escribe datos de salud del usuario.  
*Sale a:* B/schemas/seguimiento.py (L6) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/sync.py` · Alta
Botón «Sincronizar Garmin». [B/api/v1/sync.py:1]  
*Criticidad:* Sin él no entran datos nuevos.  
*Sale a:* B/schemas/sync.py (L6) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/api/v1/vistas.py` · Alta
Entrega a la web todo lo que pinta. [B/api/v1/vistas.py:1]  
*Criticidad:* Casi todas las pestañas dependen de ella.  
*Sale a:* B/api/app.py (L6), B/api/errors.py (L7), B/domain/errors.py (L8), B/schemas/vistas.py (L9), B/services/vistas_service.py (L10) · *librerías:* fastapi (L4)  
*Entra desde:* B/api/router.py:5

#### `B/main.py` · Alta
Arranca la API local y conecta cada servicio con su repositorio. [B/main.py:1-5]  
*Criticidad:* Punto único de arranque: si falla no hay web.  
*Sale a:* B/api/app.py (L14), B/api/errors.py (L15), B/api/router.py (L16), B/api/security.py (L17), B/config/logging.py (L19), B/config/settings.py (L18), B/domain/errors.py (L20), B/repositories/comidas.py (L22), B/repositories/connection.py (L23), B/repositories/entrenamientos_pdf.py (L24), B/repositories/huella.py (L25), B/repositories/notas.py (L26), B/repositories/peso.py (L27), B/repositories/plan_garmin.py (L28), B/repositories/seguimiento.py (L29), B/schemas/errors.py (L39), B/services/apuntes_service.py (L31), B/services/bascula_service.py (L32), B/services/dashboard_cache.py (L33), B/services/dashboard_service.py (L30), B/services/importador_pdf_entrenamientos.py (L34), B/services/peso_service.py (L35), B/services/plan_service.py (L30), B/services/publicacion_entrenamiento.py (L36), B/services/recalculo_service.py (L30), B/services/sincronizacion_plan.py (L37), B/services/sync_launcher.py (L38) · *librerías:* fastapi (L9), starlette (L12)  
*Entra desde:* comprobar.py:895 · *pruebas:* 12 (p. ej. backend/tests/contract/test_api_entrenamientos_pdf.py:9)

### 4.2 Órdenes de consola

#### `B/cli/backfill_stats.py` · Baja
Rellena a mano datos diarios antiguos desde una fecha. [B/cli/backfill_stats.py:1-4]  
*Criticidad:* Herramienta puntual.  
*Sale a:* B/integrations/garmin_client.py (L13), B/repositories/garmin_data.py (L14)  
*Entra desde:* ningún import de producto

#### `B/cli/copia.py` · Alta
Copia de seguridad y restauración de la base. [B/cli/copia.py:1-9]  
*Criticidad:* Única recuperación ante pérdida de datos.  
*Sale a:* B/domain/errors.py (L20), B/repositories/connection.py (L21)  
*Entra desde:* ningún import de producto · *pruebas:* 1 (p. ej. backend/tests/integration/test_copia.py:8)

#### `B/cli/dashboard_al_dia.py` · Baja
Sincroniza actividades y detalles con una sola orden. [B/cli/dashboard_al_dia.py:1-11]  
*Criticidad:* Atajo; hay lanzadores equivalentes.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto · *pruebas:* 1 (p. ej. backend/tests/unit/test_dashboard_al_dia.py:7)

#### `B/cli/datos.py` · Alta
Apunta peso y báscula y administra usuarios por consola. [B/cli/datos.py:1-16]  
*Criticidad:* Vía habitual de apuntar el peso.  
*Sale a:* B/repositories/garmin_data.py (L25), B/services/peso_service.py (L24)  
*Entra desde:* ningún import de producto

#### `B/cli/garmin_details.py` · Alta
Descarga el detalle de cada actividad. [B/cli/garmin_details.py:1-2]  
*Criticidad:* Alimenta fichas y análisis.  
*Sale a:* B/config/settings.py (L10), B/integrations/garmin_auth.py (L11), B/integrations/garmin_client.py (L11), B/repositories/garmin_data.py (L12), B/services/sync_service.py (L13)  
*Entra desde:* ningún import de producto

#### `B/cli/garmin_login.py` · Alta
Inicio de sesión en Garmin (una vez). [B/cli/garmin_login.py:1-2]  
*Criticidad:* Sin tokens no hay sincronización.  
*Sale a:* B/config/settings.py (L9), B/integrations/garmin_auth.py (L10)  
*Entra desde:* ningún import de producto

#### `B/cli/garmin_sync.py` · Alta
Descarga actividades, salud y métricas de Garmin. [B/cli/garmin_sync.py:1-7]  
*Criticidad:* Fuente de todos los datos.  
*Sale a:* B/config/settings.py (L14), B/integrations/garmin_auth.py (L15), B/integrations/garmin_client.py (L15), B/repositories/garmin_data.py (L16), B/services/sync_service.py (L17)  
*Entra desde:* ningún import de producto

#### `B/cli/plan.py` · Media
Consultar, cambiar y ver el historial del plan por consola. [B/cli/plan.py:1-12]  
*Criticidad:* Cambia el plan a mano.  
*Sale a:* B/domain/errors.py (L20), B/domain/plan_formato.py (L21), B/repositories/training_plan.py (L22)  
*Entra desde:* ningún import de producto

#### `B/cli/servidor_local.py` · Alta
Abre el panel: cierra lo anterior, compila la web y arranca API y página. [B/cli/servidor_local.py:1-7]  
*Criticidad:* Es como se abre el producto.  
*Sale a:* B/config/settings.py (L21)  
*Entra desde:* ningún import de producto · *pruebas:* 2 (p. ej. frontend/tests/test_arranque_real.py:20)

### 4.3 Configuración

#### `B/config/logging.py` · Media
Registro que oculta cadenas de conexión. [B/config/logging.py:1]  
*Criticidad:* Privacidad.  
*Sale a:* nada propio  
*Entra desde:* B/main.py:19 · *pruebas:* 1 (p. ej. backend/tests/unit/test_config.py:5)

#### `B/config/settings.py` · Alta
Puertos, límites y orígenes permitidos. [B/config/settings.py:1]  
*Criticidad:* Define la superficie de red.  
*Sale a:* nada propio  
*Entra desde:* B/api/app.py:14, B/api/security.py:3, B/api/v1/entrenamientos_pdf.py:13, B/cli/garmin_details.py:10, B/cli/garmin_login.py:9, B/cli/garmin_sync.py:14, B/cli/servidor_local.py:21, B/main.py:18, B/services/apuntes_service.py:4 · *pruebas:* 4 (p. ej. backend/tests/performance/auditoria/arranque.py:15)

### 4.4 Dominio: reglas y cálculos

#### `B/domain/calculations/actividad.py` · Media
Resume actividades, volumen y calendario. [B/domain/calculations/actividad.py:1-5]  
*Criticidad:* Pestaña Actividad.  
*Sale a:* B/domain/calculations/plan_diario.py (L9)  
*Entra desde:* B/domain/calculations/agenda.py:9, B/domain/calculations/forma_datos.py:11, B/domain/calculations/plan_semana.py:9, B/domain/calculations/recalculo.py:9, B/services/proyeccion_vistas.py:10 · *pruebas:* 1 (p. ej. backend/tests/unit/test_actividad.py:7)

#### `B/domain/calculations/agenda.py` · Alta
Valora cada día: qué estaba previsto y qué se hizo. [B/domain/calculations/agenda.py:1-5]  
*Criticidad:* Lo usan Hoy, Agenda y Plan.  
*Sale a:* B/domain/calculations/actividad.py (L9), B/domain/calculations/formato_es.py (L10), B/domain/calculations/plan_diario.py (L11), B/domain/calculations/tipos_actividad.py (L12)  
*Entra desde:* B/services/proyeccion_vistas.py:11 · *pruebas:* 2 (p. ej. backend/tests/unit/test_agenda.py:7)

#### `B/domain/calculations/articulos.py` · Baja
Pone las fechas reales en los artículos. [B/domain/calculations/articulos.py:1-2]  
*Criticidad:* Solo texto.  
*Sale a:* nada propio  
*Entra desde:* B/services/vistas_service.py:8 · *pruebas:* 1 (p. ej. backend/tests/unit/test_articulos_resumen.py:7)

#### `B/domain/calculations/bascula.py` · Baja
Diferencias entre mediciones y próxima revisión. [B/domain/calculations/bascula.py:1-4]  
*Criticidad:* Pestaña Peso.  
*Sale a:* B/domain/calculations/plan_diario.py (L7)  
*Entra desde:* B/services/vistas_service.py:9 · *pruebas:* 1 (p. ej. backend/tests/unit/test_bascula.py:7)

#### `B/domain/calculations/coherencia.py` · Media
Detecta contradicciones entre pestañas y el plan. [B/domain/calculations/coherencia.py:1-3]  
*Criticidad:* Avisa; no cambia nada.  
*Sale a:* B/domain/calculations/formato_es.py (L7), B/domain/calculations/plan_diario.py (L8), B/domain/calculations/plan_semana.py (L9)  
*Entra desde:* B/services/vistas_service.py:10, comprobar.py:192 · *pruebas:* 1 (p. ej. backend/tests/unit/test_plan_resto.py:7)

#### `B/domain/calculations/comparar.py` · Baja
Compara dos entrenamientos. [B/domain/calculations/comparar.py:1-5]  
*Criticidad:* Función opcional.  
*Sale a:* B/domain/calculations/formato_es.py (L9), B/domain/calculations/plan_diario.py (L10), B/domain/calculations/tipos_actividad.py (L11)  
*Entra desde:* B/services/vistas_service.py:9 · *pruebas:* 1 (p. ej. backend/tests/unit/test_comparar.py:7)

#### `B/domain/calculations/datos_garmin.py` · Alta
Convierte lo descargado de Garmin en datos del panel. [B/domain/calculations/datos_garmin.py:1-6]  
*Criticidad:* Si falla, todas las pestañas fallan.  
*Sale a:* nada propio  
*Entra desde:* B/services/dashboard_service.py:8 · *pruebas:* 5 (p. ej. backend/tests/integration/test_lectura_incremental.py:5)

#### `B/domain/calculations/dias_garmin.py` · Media
Un descanso con sesión en Garmin pasa a ser día de entreno. [B/domain/calculations/dias_garmin.py:1-5]  
*Criticidad:* Cambia comida y cumplimiento.  
*Sale a:* B/domain/calculations/plan_diario.py (L9)  
*Entra desde:* B/services/dashboard_service.py:9

#### `B/domain/calculations/entrenamiento.py` · Media
Cifras de actividades para el entrenador automático. [B/domain/calculations/entrenamiento.py:1-4]  
*Criticidad:* Textos del Resumen.  
*Sale a:* B/domain/calculations/plan.py (L7)  
*Entra desde:* B/domain/calculations/resumen.py:17 · *pruebas:* 1 (p. ej. backend/tests/unit/test_entrenamiento.py:5)

#### `B/domain/calculations/forma.py` · Media
Cifras de recuperación y forma. [B/domain/calculations/forma.py:1-5]  
*Criticidad:* Orientativo.  
*Sale a:* B/domain/calculations/plan.py (L8), B/domain/calculations/util.py (L9)  
*Entra desde:* B/domain/calculations/resumen.py:13 · *pruebas:* 1 (p. ej. backend/tests/unit/test_calc_forma.py:5)

#### `B/domain/calculations/forma_datos.py` · Media
Datos de la pestaña Forma. [B/domain/calculations/forma_datos.py:1-5]  
*Criticidad:* Informativo.  
*Sale a:* B/domain/calculations/actividad.py (L11), B/domain/calculations/formato_es.py (L12), B/domain/calculations/plan_diario.py (L13)  
*Entra desde:* B/services/proyeccion_vistas.py:12 · *pruebas:* 1 (p. ej. backend/tests/unit/test_forma_datos.py:7)

#### `B/domain/calculations/formato_es.py` · Media
Números y fechas en español. [B/domain/calculations/formato_es.py:1-4]  
*Criticidad:* Transversal a los textos.  
*Sale a:* nada propio  
*Entra desde:* B/domain/calculations/agenda.py:10, B/domain/calculations/coherencia.py:7, B/domain/calculations/comparar.py:9, B/domain/calculations/forma_datos.py:12, B/domain/calculations/nutricion.py:10, B/domain/calculations/plan_semana.py:10, B/services/proyeccion_vistas.py:17 · *pruebas:* 1 (p. ej. backend/tests/unit/test_nutricion.py:8)

#### `B/domain/calculations/instantanea.py` · Media
Cifras resumidas de las vistas. [B/domain/calculations/instantanea.py:1-4]  
*Criticidad:* Indicadores de Hoy.  
*Sale a:* B/domain/calculations/plan_diario.py (L7)  
*Entra desde:* B/services/proyeccion_vistas.py:13

#### `B/domain/calculations/nutricion.py` · Media
Qué comer según el día. [B/domain/calculations/nutricion.py:1-5]  
*Criticidad:* Pestaña Nutrición y Hoy.  
*Sale a:* B/domain/calculations/formato_es.py (L10), B/domain/calculations/plan_diario.py (L11), B/domain/calculations/textos_nutricion.py (L9)  
*Entra desde:* B/services/proyeccion_vistas.py:14 · *pruebas:* 2 (p. ej. backend/tests/unit/test_calendario_nutricion.py:7)

#### `B/domain/calculations/peso.py` · Media
Tendencia de peso. [B/domain/calculations/peso.py:1-5]  
*Criticidad:* Resumen y Nutrición.  
*Sale a:* B/domain/calculations/plan.py (L8)  
*Entra desde:* B/domain/calculations/resumen.py:20 · *pruebas:* 1 (p. ej. backend/tests/unit/test_calc_peso.py:4)

#### `B/domain/calculations/plan.py` · Alta
Semanas, carreras y cuentas del plan. [B/domain/calculations/plan.py:1-5]  
*Criticidad:* Base de casi todos los cálculos.  
*Sale a:* nada propio  
*Entra desde:* B/domain/calculations/entrenamiento.py:7, B/domain/calculations/forma.py:8, B/domain/calculations/peso.py:8, B/domain/calculations/resumen.py:7 · *pruebas:* 1 (p. ej. backend/tests/unit/test_calc_plan.py:7)

#### `B/domain/calculations/plan_diario.py` · Alta
Qué toca cada día, con fuerza y carrera separadas. [B/domain/calculations/plan_diario.py:1-6]  
*Criticidad:* Define la sesión de hoy.  
*Sale a:* nada propio  
*Entra desde:* B/domain/calculations/actividad.py:9, B/domain/calculations/agenda.py:11, B/domain/calculations/bascula.py:7, B/domain/calculations/coherencia.py:8, B/domain/calculations/comparar.py:10, B/domain/calculations/dias_garmin.py:9, B/domain/calculations/forma_datos.py:13, B/domain/calculations/instantanea.py:7, B/domain/calculations/nutricion.py:11, B/domain/calculations/plan_pasos.py:9, B/domain/calculations/plan_semana.py:11, B/domain/calculations/salud.py:9, B/services/proyeccion_vistas.py:18, B/services/vistas_service.py:11 · *pruebas:* 5 (p. ej. backend/tests/unit/test_agenda.py:8)

#### `B/domain/calculations/plan_pasos.py` · Media
Qué hacer en cada sesión, paso a paso. [B/domain/calculations/plan_pasos.py:1-5]  
*Criticidad:* Ficha de sesión.  
*Sale a:* B/domain/calculations/plan_diario.py (L9)  
*Entra desde:* B/services/proyeccion_vistas.py:15 · *pruebas:* 1 (p. ej. backend/tests/unit/test_plan_resto.py:8)

#### `B/domain/calculations/plan_semana.py` · Alta
Tarjeta de Hoy, semanas, fases y cumplimiento. [B/domain/calculations/plan_semana.py:1-5]  
*Criticidad:* Hoy y Plan.  
*Sale a:* B/domain/calculations/actividad.py (L9), B/domain/calculations/formato_es.py (L10), B/domain/calculations/plan_diario.py (L11), B/domain/calculations/tipos_actividad.py (L12)  
*Entra desde:* B/domain/calculations/coherencia.py:9, B/services/proyeccion_vistas.py:16 · *pruebas:* 1 (p. ej. backend/tests/unit/test_plan_resto.py:9)

#### `B/domain/calculations/publicacion.py` · Alta
Decide qué se puede afirmar de una subida a Garmin y si se reintenta. [B/domain/calculations/publicacion.py:1-5]  
*Criticidad:* Evita entrenamientos duplicados.  
*Sale a:* nada propio  
*Entra desde:* B/repositories/entrenamientos_pdf.py:9, B/repositories/plan_garmin.py:9, B/repositories/training_plan.py:6, B/services/publicacion_entrenamiento.py:10 · *pruebas:* 1 (p. ej. backend/tests/unit/dobles_pdf.py:4)

#### `B/domain/calculations/recalculo.py` · Alta
Reglas para recortar o mantener las dos semanas siguientes. [B/domain/calculations/recalculo.py:1-5]  
*Criticidad:* Modifica el plan de entrenamiento.  
*Sale a:* B/domain/calculations/actividad.py (L9)  
*Entra desde:* B/services/recalculo_service.py:5

#### `B/domain/calculations/resumen.py` · Media
Volumen semanal y consejos del entrenador automático. [B/domain/calculations/resumen.py:1-4]  
*Criticidad:* Pestaña Resumen.  
*Sale a:* B/domain/calculations/entrenamiento.py (L17), B/domain/calculations/forma.py (L13), B/domain/calculations/peso.py (L20), B/domain/calculations/plan.py (L7), B/domain/calculations/util.py (L16)  
*Entra desde:* B/services/dashboard_service.py:10, B/services/proyeccion_vistas.py:19 · *pruebas:* 4 (p. ej. backend/tests/golden/capturar_coach.py:63)

#### `B/domain/calculations/salud.py` · Media
«¿Entreno hoy como está previsto?» y pasos. [B/domain/calculations/salud.py:1-5]  
*Criticidad:* Orientación de salud.  
*Sale a:* B/domain/calculations/plan_diario.py (L9)  
*Entra desde:* B/services/proyeccion_vistas.py:15 · *pruebas:* 1 (p. ej. backend/tests/unit/test_salud.py:7)

#### `B/domain/calculations/textos_nutricion.py` · Baja
Textos fijos de nutrición. [B/domain/calculations/textos_nutricion.py:1-4]  
*Criticidad:* Solo texto.  
*Sale a:* nada propio  
*Entra desde:* B/domain/calculations/nutricion.py:9

#### `B/domain/calculations/tipos_actividad.py` · Baja
Nombre, icono y color de cada deporte. [B/domain/calculations/tipos_actividad.py:1]  
*Criticidad:* Presentación.  
*Sale a:* nada propio  
*Entra desde:* B/domain/calculations/agenda.py:12, B/domain/calculations/comparar.py:11, B/domain/calculations/plan_semana.py:12, B/services/proyeccion_vistas.py:20

#### `B/domain/calculations/util.py` · Baja
Utilidades numéricas. [B/domain/calculations/util.py:1]  
*Criticidad:* Trivial.  
*Sale a:* nada propio  
*Entra desde:* B/domain/calculations/forma.py:9, B/domain/calculations/resumen.py:16 · *pruebas:* 1 (p. ej. backend/tests/unit/test_calc_forma.py:6)

#### `B/domain/entities.py` · Baja
Entidades del dominio. [B/domain/entities.py:1]  
*Criticidad:* Apenas usadas.  
*Sale a:* nada propio  
*Entra desde:* B/repositories/user_context.py:2

#### `B/domain/errors.py` · Media
Errores con mensajes que se pueden enseñar. [B/domain/errors.py:1]  
*Criticidad:* Privacidad en los mensajes.  
*Sale a:* nada propio  
*Entra desde:* B/api/v1/vistas.py:8, B/cli/copia.py:20, B/cli/plan.py:20, B/domain/plan_formato.py:4, B/main.py:20, B/repositories/connection.py:13, B/repositories/garmin_data.py:7, B/repositories/plan_garmin.py:10, B/repositories/training_plan.py:7, B/services/apuntes_service.py:5, B/services/bascula_service.py:4, B/services/dashboard_service.py:11, B/services/peso_service.py:4, B/services/plan_service.py:10, B/services/publicacion_entrenamiento.py:11, B/services/sincronizacion_plan.py:9, B/services/sync_launcher.py:7, B/services/sync_service.py:11, B/services/vistas_service.py:12, comprobar.py:194 · *pruebas:* 18 (p. ej. backend/tests/contract/test_dashboard.py:11)

#### `B/domain/plan_formato.py` · Alta
Forma del plan: montarlo, rellenar el objetivo y aplicar cambios. [B/domain/plan_formato.py:1]  
*Criticidad:* Todo cambio del plan pasa por aquí.  
*Sale a:* B/domain/errors.py (L4)  
*Entra desde:* B/api/v1/plan.py:7, B/cli/plan.py:21, B/repositories/training_plan.py:5, B/schemas/plan.py:6, B/services/plan_service.py:9, comprobar.py:1239 · *pruebas:* 4 (p. ej. backend/tests/contract/test_plan_sync.py:6)

#### `B/domain/plan_validacion.py` · Alta
Valida el plan antes de guardarlo. [B/domain/plan_validacion.py:1-5]  
*Criticidad:* Evita un plan roto.  
*Sale a:* nada propio  
*Entra desde:* B/repositories/training_plan.py:5, comprobar.py:246 · *pruebas:* 2 (p. ej. backend/tests/unit/test_guardas_regresion.py:9)

#### `B/domain/ports.py` · Baja
Interfaces previstas para repositorios e integraciones. [B/domain/ports.py:1-4]  
*Criticidad:* Nadie las usa.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

### 4.5 Integraciones externas

#### `B/integrations/garmin_auth.py` · Alta
Sabe dónde están los tokens de Garmin. [B/integrations/garmin_auth.py:1-5]  
*Criticidad:* Credenciales.  
*Sale a:* nada propio · *librerías:* garminconnect (L19)  
*Entra desde:* B/cli/garmin_details.py:11, B/cli/garmin_login.py:10, B/cli/garmin_sync.py:15, B/integrations/garmin_client.py:2

#### `B/integrations/garmin_client.py` · Alta
Abre la sesión con Garmin. [B/integrations/garmin_client.py:1]  
*Criticidad:* Toda llamada a Garmin la necesita.  
*Sale a:* B/integrations/garmin_auth.py (L2) · *librerías:* garminconnect (L7)  
*Entra desde:* B/cli/backfill_stats.py:13, B/cli/garmin_details.py:11, B/cli/garmin_sync.py:15, B/integrations/garmin_entrenamientos.py:8

#### `B/integrations/garmin_entrenamientos.py` · Alta
Crea y programa un entrenamiento en Garmin. [B/integrations/garmin_entrenamientos.py:1-5]  
*Criticidad:* Escribe en la cuenta real.  
*Sale a:* B/integrations/garmin_client.py (L8) · *librerías:* garminconnect (L58)  
*Entra desde:* B/integrations/garmin_plan.py:11, B/services/publicacion_entrenamiento.py:12 · *pruebas:* 3 (p. ej. backend/tests/fixtures/plan_garmin.py:2)

#### `B/integrations/garmin_plan.py` · Alta
Lee el calendario de Garmin. [B/integrations/garmin_plan.py:1-5]  
*Criticidad:* Base de la sincronización del plan.  
*Sale a:* B/integrations/garmin_entrenamientos.py (L11), B/schemas/entrenamientos_pdf.py (L12) · *librerías:* pydantic (L9)  
*Entra desde:* B/services/recalculo_service.py:6, B/services/sincronizacion_plan.py:10 · *pruebas:* 1 (p. ej. backend/tests/unit/dobles_plan_garmin.py:5)

#### `B/integrations/mcp_boundary.py` · Baja
Hueco para una integración futura que no existe. [B/integrations/mcp_boundary.py:1-6]  
*Criticidad:* Sin uso.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `B/integrations/ollama_local.py` · Media
IA local para interpretar celdas del PDF. [B/integrations/ollama_local.py:1-5]  
*Criticidad:* Opcional y revisada por el usuario.  
*Sale a:* nada propio  
*Entra desde:* B/api/v1/entrenamientos_pdf.py:14, B/services/importador_pdf_entrenamientos.py:17 · *pruebas:* 2 (p. ej. backend/tests/contract/test_api_entrenamientos_pdf.py:8)

#### `B/integrations/sync_runner.py` · Alta
Lanza los dos programas de sincronización. [B/integrations/sync_runner.py:1]  
*Criticidad:* Lo usa el botón Sincronizar.  
*Sale a:* nada propio  
*Entra desde:* B/services/sync_launcher.py:8

### 4.6 Repositorios (datos)

#### `B/repositories/comidas.py` · Media
Guarda la agenda de comidas. [B/repositories/comidas.py:1]  
*Criticidad:* Datos del usuario.  
*Sale a:* B/repositories/connection.py (L2)  
*Entra desde:* B/main.py:22 · *pruebas:* 1 (p. ej. backend/tests/integration/test_repositories.py:13)

#### `B/repositories/connection.py` · Alta
Conexión a la base local y usuario activo. [B/repositories/connection.py:1-5]  
*Criticidad:* Todo dato pasa por aquí; rechaza hosts externos.  
*Sale a:* B/domain/errors.py (L13) · *librerías:* pg8000 (L64)  
*Entra desde:* B/cli/copia.py:21, B/main.py:23, B/repositories/comidas.py:2, B/repositories/entrenamientos_pdf.py:10, B/repositories/garmin_data.py:8, B/repositories/huella.py:3, B/repositories/notas.py:2, B/repositories/plan_codigo.py:8, B/repositories/plan_garmin.py:11, B/repositories/seguimiento.py:4, B/repositories/training_plan.py:8, B/repositories/user_context.py:3, B/services/recalculo_service.py:7 · *pruebas:* 11 (p. ej. backend/tests/integration/pg_efimero.py:64)

#### `B/repositories/entrenamientos_pdf.py` · Alta
Guarda importaciones de PDF y publicaciones. [B/repositories/entrenamientos_pdf.py:1-4]  
*Criticidad:* Garantiza no subir dos veces.  
*Sale a:* B/domain/calculations/publicacion.py (L9), B/repositories/connection.py (L10)  
*Entra desde:* B/main.py:24, B/repositories/huella.py:4, B/repositories/training_plan.py:9 · *pruebas:* 2 (p. ej. backend/tests/contract/test_api_entrenamientos_pdf.py:10)

#### `B/repositories/garmin_data.py` · Alta
Única puerta a los datos descargados de Garmin. [B/repositories/garmin_data.py:1-2]  
*Criticidad:* Datos centrales del producto.  
*Sale a:* B/domain/errors.py (L7), B/repositories/connection.py (L8)  
*Entra desde:* B/cli/backfill_stats.py:14, B/cli/datos.py:25, B/cli/garmin_details.py:12, B/cli/garmin_sync.py:16, B/repositories/peso.py:2, B/services/bascula_service.py:6, B/services/dashboard_service.py:12, B/services/recalculo_service.py:7 · *pruebas:* 11 (p. ej. backend/tests/contract/test_peso_plan.py:5)

#### `B/repositories/huella.py` · Media
Detecta si algo cambió para no recalcular. [B/repositories/huella.py:1-2]  
*Criticidad:* Un fallo enseña datos viejos.  
*Sale a:* B/repositories/connection.py (L3), B/repositories/entrenamientos_pdf.py (L4)  
*Entra desde:* B/main.py:25 · *pruebas:* 3 (p. ej. backend/tests/integration/test_plan_sesiones.py:10)

#### `B/repositories/notas.py` · Media
Guarda las notas. [B/repositories/notas.py:1]  
*Criticidad:* Datos del usuario.  
*Sale a:* B/repositories/connection.py (L2)  
*Entra desde:* B/main.py:26 · *pruebas:* 2 (p. ej. backend/tests/integration/test_repositories.py:13)

#### `B/repositories/peso.py` · Media
Lee y escribe peso y báscula. [B/repositories/peso.py:1]  
*Criticidad:* Datos de salud.  
*Sale a:* B/repositories/garmin_data.py (L2)  
*Entra desde:* B/main.py:27, B/services/bascula_service.py:5, B/services/peso_service.py:5

#### `B/repositories/plan_codigo.py` · Alta
Saca de ui/plan.js los tipos de día que el plan debe cumplir. [B/repositories/plan_codigo.py:1-3]  
*Criticidad:* La validación del plan depende de él.  
*Sale a:* B/repositories/connection.py (L8)  
*Entra desde:* B/repositories/training_plan.py:8, comprobar.py:247 · *pruebas:* 2 (p. ej. backend/tests/unit/test_guardas_regresion.py:10)

#### `B/repositories/plan_garmin.py` · Alta
Refleja el calendario de Garmin en la base. [B/repositories/plan_garmin.py:1-5]  
*Criticidad:* Borra sesiones futuras que ya no estén en Garmin.  
*Sale a:* B/domain/calculations/publicacion.py (L9), B/domain/errors.py (L10), B/repositories/connection.py (L11)  
*Entra desde:* B/main.py:28 · *pruebas:* 1 (p. ej. backend/tests/integration/test_sincronizacion_plan.py:4)

#### `B/repositories/seguimiento.py` · Media
Guarda el registro diario. [B/repositories/seguimiento.py:1]  
*Criticidad:* Datos de salud.  
*Sale a:* B/repositories/connection.py (L4)  
*Entra desde:* B/main.py:29, B/services/recalculo_service.py:7

#### `B/repositories/training_plan.py` · Alta
Lee y escribe el plan. [B/repositories/training_plan.py:1]  
*Criticidad:* Único dueño del plan.  
*Sale a:* B/domain/calculations/publicacion.py (L6), B/domain/errors.py (L7), B/domain/plan_formato.py (L5), B/domain/plan_validacion.py (L5), B/repositories/connection.py (L8), B/repositories/entrenamientos_pdf.py (L9), B/repositories/plan_codigo.py (L8)  
*Entra desde:* B/cli/plan.py:22, B/services/dashboard_service.py:12, B/services/plan_service.py:11, B/services/recalculo_service.py:7, comprobar.py:195 · *pruebas:* 7 (p. ej. backend/tests/golden/referencia.py:114)

#### `B/repositories/user_context.py` · Baja
Contexto de usuario alternativo. [B/repositories/user_context.py:1]  
*Criticidad:* Sin uso.  
*Sale a:* B/domain/entities.py (L2), B/repositories/connection.py (L3)  
*Entra desde:* ningún import de producto

### 4.7 Servicios (casos de uso)

#### `B/services/apuntes_service.py` · Media
Reglas de notas y comidas. [B/services/apuntes_service.py:1]  
*Criticidad:* Datos del usuario.  
*Sale a:* B/config/settings.py (L4), B/domain/errors.py (L5)  
*Entra desde:* B/main.py:31, B/services/bascula_service.py:7, B/services/peso_service.py:6

#### `B/services/bascula_service.py` · Media
Reglas de la báscula. [B/services/bascula_service.py:1]  
*Criticidad:* Datos de salud.  
*Sale a:* B/domain/errors.py (L4), B/repositories/garmin_data.py (L6), B/repositories/peso.py (L5), B/services/apuntes_service.py (L7), B/services/peso_service.py (L8)  
*Entra desde:* B/main.py:32 · *pruebas:* 1 (p. ej. backend/tests/integration/test_repositories.py:15)

#### `B/services/dashboard_cache.py` · Media
Guarda la última lectura. [B/services/dashboard_cache.py:1-5]  
*Criticidad:* Rendimiento y frescura.  
*Sale a:* B/services/vistas_service.py (L12)  
*Entra desde:* B/main.py:33 · *pruebas:* 4 (p. ej. backend/tests/performance/auditoria/perfiles.py:25)

#### `B/services/dashboard_service.py` · Alta
Lee, calcula y compone el panel. [B/services/dashboard_service.py:1-4]  
*Criticidad:* Origen de las vistas.  
*Sale a:* B/domain/calculations/datos_garmin.py (L8), B/domain/calculations/dias_garmin.py (L9), B/domain/calculations/resumen.py (L10), B/domain/errors.py (L11), B/repositories/garmin_data.py (L12), B/repositories/training_plan.py (L12), B/schemas/dashboard.py (L13)  
*Entra desde:* B/main.py:30 · *pruebas:* 8 (p. ej. backend/tests/golden/referencia.py:115)

#### `B/services/importador_pdf_entrenamientos.py` · Media
Lee el calendario mensual del club en PDF. [B/services/importador_pdf_entrenamientos.py:1-6]  
*Criticidad:* El usuario revisa antes de subir.  
*Sale a:* B/integrations/ollama_local.py (L17), B/schemas/entrenamientos_pdf.py (L18), B/services/notacion_entrenamientos.py (L19) · *librerías:* pydantic (L15), pypdf (L80)  
*Entra desde:* B/api/v1/entrenamientos_pdf.py:17, B/main.py:34, B/services/publicacion_entrenamiento.py:13 · *pruebas:* 3 (p. ej. backend/tests/contract/test_api_entrenamientos_pdf.py:11)

#### `B/services/notacion_entrenamientos.py` · Media
Entiende la notación de series del club. [B/services/notacion_entrenamientos.py:1-5]  
*Criticidad:* Si falla, se corrige a mano.  
*Sale a:* nada propio  
*Entra desde:* B/services/importador_pdf_entrenamientos.py:19

#### `B/services/peso_service.py` · Media
Reglas de los pesajes. [B/services/peso_service.py:1]  
*Criticidad:* Datos de salud.  
*Sale a:* B/domain/errors.py (L4), B/repositories/peso.py (L5), B/services/apuntes_service.py (L6)  
*Entra desde:* B/cli/datos.py:24, B/main.py:35, B/services/bascula_service.py:8 · *pruebas:* 1 (p. ej. backend/tests/integration/test_repositories.py:16)

#### `B/services/plan_service.py` · Alta
Leer y cambiar el plan validándolo entero. [B/services/plan_service.py:1-5]  
*Criticidad:* Protege el plan.  
*Sale a:* B/domain/errors.py (L10), B/domain/plan_formato.py (L9), B/repositories/training_plan.py (L11)  
*Entra desde:* B/main.py:30 · *pruebas:* 2 (p. ej. backend/tests/contract/test_plan_sync.py:9)

#### `B/services/proyeccion_vistas.py` · Alta
Arma lo que enseña cada pestaña. [B/services/proyeccion_vistas.py:1-5]  
*Criticidad:* Fichero más transversal de la web.  
*Sale a:* B/domain/calculations/actividad.py (L10), B/domain/calculations/agenda.py (L11), B/domain/calculations/forma_datos.py (L12), B/domain/calculations/formato_es.py (L17), B/domain/calculations/instantanea.py (L13), B/domain/calculations/nutricion.py (L14), B/domain/calculations/plan_diario.py (L18), B/domain/calculations/plan_pasos.py (L15), B/domain/calculations/plan_semana.py (L16), B/domain/calculations/resumen.py (L19), B/domain/calculations/salud.py (L15), B/domain/calculations/tipos_actividad.py (L20)  
*Entra desde:* B/services/vistas_service.py:13 · *pruebas:* 4 (p. ej. backend/tests/integration/test_proyeccion_vistas.py:8)

#### `B/services/publicacion_entrenamiento.py` · Alta
Sube una sesión a Garmin solo con confirmación y sin repetir. [B/services/publicacion_entrenamiento.py:1-7]  
*Criticidad:* Escritura externa irreversible.  
*Sale a:* B/domain/calculations/publicacion.py (L10), B/domain/errors.py (L11), B/integrations/garmin_entrenamientos.py (L12), B/services/importador_pdf_entrenamientos.py (L13)  
*Entra desde:* B/api/v1/entrenamientos_pdf.py:18, B/main.py:36 · *pruebas:* 3 (p. ej. backend/tests/contract/test_api_entrenamientos_pdf.py:12)

#### `B/services/recalculo_service.py` · Alta
Aplica el recálculo: plan, Garmin y copia local. [B/services/recalculo_service.py:1]  
*Criticidad:* Escribe en plan y Garmin.  
*Sale a:* B/domain/calculations/recalculo.py (L5), B/integrations/garmin_plan.py (L6), B/repositories/connection.py (L7), B/repositories/garmin_data.py (L7), B/repositories/seguimiento.py (L7), B/repositories/training_plan.py (L7)  
*Entra desde:* B/main.py:30

#### `B/services/sincronizacion_plan.py` · Alta
Lleva el calendario de Garmin a la base. [B/services/sincronizacion_plan.py:1-4]  
*Criticidad:* Cambia el plan visible.  
*Sale a:* B/domain/errors.py (L9), B/integrations/garmin_plan.py (L10)  
*Entra desde:* B/main.py:37 · *pruebas:* 2 (p. ej. backend/tests/contract/test_plan_garmin.py:6)

#### `B/services/sync_launcher.py` · Alta
Una sola sincronización a la vez, con límite de tiempo. [B/services/sync_launcher.py:1-2]  
*Criticidad:* Evita solapes.  
*Sale a:* B/domain/errors.py (L7), B/integrations/sync_runner.py (L8)  
*Entra desde:* B/main.py:38 · *pruebas:* 6 (p. ej. backend/tests/contract/test_openapi.py:13)

#### `B/services/sync_service.py` · Alta
La sincronización incremental con Garmin. [B/services/sync_service.py:1-6]  
*Criticidad:* Entrada de todos los datos.  
*Sale a:* B/domain/errors.py (L11)  
*Entra desde:* B/cli/garmin_details.py:13, B/cli/garmin_sync.py:17

#### `B/services/vistas_service.py` · Media
Une las vistas con lo que solo necesita la web. [B/services/vistas_service.py:1-5]  
*Criticidad:* Composición.  
*Sale a:* B/domain/calculations/articulos.py (L8), B/domain/calculations/bascula.py (L9), B/domain/calculations/coherencia.py (L10), B/domain/calculations/comparar.py (L9), B/domain/calculations/plan_diario.py (L11), B/domain/errors.py (L12), B/services/proyeccion_vistas.py (L13)  
*Entra desde:* B/api/v1/vistas.py:10, B/services/dashboard_cache.py:12 · *pruebas:* 4 (p. ej. backend/tests/integration/test_vistas.py:15)

### 4.8 Contratos de la API

#### `B/schemas/apuntes.py` · Media
Forma de notas y comidas. [B/schemas/apuntes.py:1]  
*Criticidad:* Valida entradas.  
*Sale a:* B/schemas/common.py (L4) · *librerías:* pydantic (L2)  
*Entra desde:* B/api/v1/comidas.py:7, B/api/v1/notas.py:7

#### `B/schemas/bascula.py` · Media
Forma de una medición. [B/schemas/bascula.py:1]  
*Criticidad:* Valida entradas.  
*Sale a:* B/schemas/common.py (L6) · *librerías:* pydantic (L4)  
*Entra desde:* B/api/v1/bascula.py:5

#### `B/schemas/common.py` · Media
Rechaza campos desconocidos. [B/schemas/common.py:1]  
*Criticidad:* Validación común.  
*Sale a:* nada propio · *librerías:* pydantic (L2)  
*Entra desde:* B/schemas/apuntes.py:4, B/schemas/bascula.py:6, B/schemas/dashboard.py:8, B/schemas/peso.py:4, B/schemas/plan.py:7, B/schemas/plan_garmin.py:2, B/schemas/recalculo.py:4, B/schemas/seguimiento.py:6, B/schemas/sync.py:2, B/schemas/vistas.py:4

#### `B/schemas/dashboard.py` · Baja
Forma de la respuesta completa. [B/schemas/dashboard.py:1-2]  
*Criticidad:* Contrato sin uso en la web.  
*Sale a:* B/schemas/common.py (L8) · *librerías:* pydantic (L5)  
*Entra desde:* B/api/v1/dashboard.py:6, B/services/dashboard_service.py:13 · *pruebas:* 4 (p. ej. backend/tests/contract/test_dashboard.py:13)

#### `B/schemas/entrenamientos_pdf.py` · Alta
Forma de las sesiones y pasos que se suben a Garmin. [B/schemas/entrenamientos_pdf.py:1-5]  
*Criticidad:* Filtra lo que llega a Garmin.  
*Sale a:* nada propio · *librerías:* pydantic (L10)  
*Entra desde:* B/api/v1/entrenamientos_pdf.py:15, B/integrations/garmin_plan.py:12, B/schemas/formas.py:11, B/services/importador_pdf_entrenamientos.py:18 · *pruebas:* 2 (p. ej. backend/tests/integration/test_plan_sesiones.py:11)

#### `B/schemas/errors.py` · Baja
Forma de los errores. [B/schemas/errors.py:1]  
*Criticidad:* Presentación.  
*Sale a:* nada propio · *librerías:* pydantic (L4)  
*Entra desde:* B/api/app.py:15, B/api/errors.py:2, B/main.py:39 · *pruebas:* 1 (p. ej. backend/tests/unit/test_errors.py:6)

#### `B/schemas/formas.py` · Media
Contrato de los datos que pinta la web. [B/schemas/formas.py:1-6]  
*Criticidad:* De él salen los tipos de React.  
*Sale a:* B/schemas/entrenamientos_pdf.py (L11) · *librerías:* pydantic (L9)  
*Entra desde:* B/api/app.py:16 · *pruebas:* 1 (p. ej. backend/tests/contract/test_formas.py:8)

#### `B/schemas/peso.py` · Media
Forma de un pesaje. [B/schemas/peso.py:1]  
*Criticidad:* Valida entradas.  
*Sale a:* B/schemas/common.py (L4) · *librerías:* pydantic (L2)  
*Entra desde:* B/api/v1/bascula.py:6, B/api/v1/peso.py:5

#### `B/schemas/plan.py` · Media
Forma de un cambio de plan. [B/schemas/plan.py:1]  
*Criticidad:* Exige versión leída.  
*Sale a:* B/domain/plan_formato.py (L6), B/schemas/common.py (L7) · *librerías:* pydantic (L4)  
*Entra desde:* B/api/v1/plan.py:8

#### `B/schemas/plan_garmin.py` · Baja
Recuentos de la sincronización del plan. [B/schemas/plan_garmin.py:1]  
*Criticidad:* Informativo.  
*Sale a:* B/schemas/common.py (L2)  
*Entra desde:* B/api/v1/plan_garmin.py:7

#### `B/schemas/recalculo.py` · Media
Forma de la propuesta de recálculo. [B/schemas/recalculo.py:1]  
*Criticidad:* Contrato de una acción que cambia el plan.  
*Sale a:* B/schemas/common.py (L4)  
*Entra desde:* B/api/v1/recalculo.py:4

#### `B/schemas/seguimiento.py` · Media
Forma y límites del registro diario. [B/schemas/seguimiento.py:1]  
*Criticidad:* Valida datos de salud.  
*Sale a:* B/schemas/common.py (L6) · *librerías:* pydantic (L4)  
*Entra desde:* B/api/v1/seguimiento.py:6

#### `B/schemas/sync.py` · Media
Sincronizar no admite parámetros. [B/schemas/sync.py:1]  
*Criticidad:* Impide opciones destructivas.  
*Sale a:* B/schemas/common.py (L2)  
*Entra desde:* B/api/v1/sync.py:6

#### `B/schemas/vistas.py` · Media
Forma de vistas y comparación. [B/schemas/vistas.py:1]  
*Criticidad:* Contrato.  
*Sale a:* B/schemas/common.py (L4)  
*Entra desde:* B/api/v1/vistas.py:9 · *pruebas:* 1 (p. ej. backend/tests/performance/auditoria/perfiles.py:26)

### 4.9 Base de datos

#### `backend/db/migrations/0057_deshacer.sql` · Baja
Vuelta atrás de la anterior. [backend/db/migrations/0057_deshacer.sql:1-2]  
*Criticidad:* Uso excepcional.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0057_usuarios.sql` · Media
Pasa los datos a tener dueño. [backend/db/migrations/0057_usuarios.sql:1-4]  
*Criticidad:* Ya aplicada; solo para bases antiguas.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0060_bascula.sql` · Baja
Crea la tabla de báscula. [backend/db/migrations/0060_bascula.sql:1-2]  
*Criticidad:* Histórica.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0064_comidas.sql` · Baja
Crea la agenda de comidas. [backend/db/migrations/0064_comidas.sql:1-2]  
*Criticidad:* Histórica.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0099_plan_sesiones.sql` · Media
Crea las sesiones publicadas del plan. [backend/db/migrations/0099_plan_sesiones.sql:1-2]  
*Criticidad:* Necesaria para Plan.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0100_un_solo_boton.sql` · Alta
Borra tablas de la comparación anterior; no se puede deshacer. [backend/db/migrations/0100_un_solo_boton.sql:1-2]  
*Criticidad:* Destructiva.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0101_imc_bascula.sql` · Baja
Añade el IMC. [backend/db/migrations/0101_imc_bascula.sql:1]  
*Criticidad:* Columna opcional.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/migrations/0102_seguimiento.sql` · Media
Crea el registro diario. [backend/db/migrations/0102_seguimiento.sql:1]  
*Criticidad:* Necesaria para Seguimiento.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `backend/db/schema.sql` · Alta
Define todas las tablas y la separación por usuario. [backend/db/schema.sql:1-2]  
*Criticidad:* Estructura de los datos.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

### 4.10 Web: base, datos y componentes

#### `F/api/client.ts` · Alta
Cliente de la API con la cabecera de seguridad. [F/api/client.ts:1]  
*Criticidad:* Todo dato entra por aquí.  
*Sale a:* F/api/errors.ts (L3), F/api/etagCache.ts (L4) · *librerías:* openapi-fetch (L2)  
*Entra desde:* F/data/connected.ts:1, F/features/entrenamientos/api.ts:2, F/features/plan/SincronizarPlan.tsx:3 · *pruebas:* 2 (p. ej. frontend/tests/integration/api/errores.test.ts:3)

#### `F/api/errors.ts` · Media
Errores en español. [F/api/errors.ts:1]  
*Criticidad:* Mensajes.  
*Sale a:* nada propio  
*Entra desde:* F/api/client.ts:3, F/app/providers.tsx:3, F/components/common/States.tsx:2, F/components/layout/SyncButton.tsx:3, F/features/entrenamientos/EntrenamientosPage.tsx:3, F/features/entrenamientos/Pendientes.tsx:3, F/features/entrenamientos/RevisionSesion.tsx:4, F/features/hoy/Recalcular.tsx:3, F/features/plan/SincronizarPlan.tsx:4 · *pruebas:* 4 (p. ej. frontend/tests/integration/features/apuntes.test.tsx:5)

#### `F/api/etagCache.ts` · Baja
No vuelve a descargar lo que no cambió. [F/api/etagCache.ts:1]  
*Criticidad:* Rendimiento.  
*Sale a:* nada propio  
*Entra desde:* F/api/client.ts:4 · *pruebas:* 1 (p. ej. frontend/tests/integration/api/etagCache.test.ts:3)

#### `F/api/mutations.ts` · Media
Guardar notas y comidas y releer. [F/api/mutations.ts:4]  
*Criticidad:* Escribe datos.  
*Sale a:* F/data/source.ts (L2) · *librerías:* @tanstack/react-query (L1)  
*Entra desde:* F/features/notas/NotasPage.tsx:2, F/features/nutricion/MealCalendar.tsx:3

#### `F/api/queryKeys.ts` · Baja
Nombres de la caché. [F/api/queryKeys.ts:1]  
*Criticidad:* Interno.  
*Sale a:* nada propio  
*Entra desde:* F/data/queries.ts:2, F/features/actividad/ActivityComparison.tsx:5, F/features/entrenamientos/usePublicaciones.ts:4, F/features/notas/NotasPage.tsx:3, F/features/nutricion/MealCalendar.tsx:4, F/features/plan/SincronizarPlan.tsx:5, F/features/seguimiento/Datos.tsx:3, F/features/seguimiento/SeguimientoPage.tsx:3

#### `F/api/types.ts` · Media
Nombres cortos de los tipos del contrato. [F/api/types.ts:1]  
*Criticidad:* Contrato.  
*Sale a:* nada propio  
*Entra desde:* F/components/common/QueryView.tsx:4, F/data/connected.ts:2, F/data/source.ts:16, F/features/actividad/ActivityCharts.tsx:3, F/features/actividad/ActivityComparison.tsx:6, F/features/actividad/ActivityDetailPage.tsx:2, F/features/actividad/ActivityListPage.tsx:2, F/features/actividad/hooks/filtros.ts:2, F/features/actividad/hooks/seleccion.ts:2, F/features/agenda/AgendaPage.tsx:2, F/features/articulos/ArticulosPage.tsx:3, F/features/fichas/FichaSesion.tsx:1, F/features/forma/Diario.tsx:3, F/features/forma/FormaPage.tsx:1, F/features/forma/Marcas.tsx:2, F/features/forma/TarjetasGarmin.tsx:1, F/features/forma/UmbralLactato.tsx:1, F/features/forma/Vo2yPrediccion.tsx:1, F/features/hoy/HoyPage.tsx:3, F/features/hoy/KpiRow.tsx:2, F/features/hoy/PasosHoy.tsx:1, F/features/hoy/Recuperacion.tsx:2, F/features/hoy/SemanaActual.tsx:2, F/features/notas/NotasPage.tsx:4, F/features/notas/agrupar.ts:3, F/features/nutricion/CalendarioDietas.tsx:3, F/features/nutricion/MealCalendar.tsx:5, F/features/nutricion/NutricionPage.tsx:2, F/features/nutricion/comidas.ts:2, F/features/peso/PesoPage.tsx:2, F/features/peso/WeightCharts.tsx:1, F/features/plan/Calendario.tsx:2, F/features/plan/Cumplimiento.tsx:1, F/features/plan/PlanPage.tsx:2, F/features/plan/dia.ts:2, F/features/resumen/ResumenPage.tsx:1, F/features/seguimiento/Datos.tsx:4, F/features/seguimiento/RegistroDia.tsx:2, F/features/seguimiento/SeguimientoPage.tsx:4, F/features/seguimiento/Semanas.tsx:1, F/features/seguimiento/reglas.ts:2 · *pruebas:* 3 (p. ej. F/test/render.tsx:5)

#### `F/app/App.tsx` · Alta
Monta la aplicación y sus rutas. [F/app/App.tsx:6]  
*Criticidad:* Raíz.  
*Sale a:* F/app/providers.tsx (L3), F/app/router.tsx (L4), F/data/source.ts (L2) · *librerías:* react-router (L1)  
*Entra desde:* F/main.tsx:3 · *pruebas:* 1 (p. ej. F/test/render.tsx:4)

#### `F/app/config.ts` · Media
De dónde salen los datos (API local). [F/app/config.ts:1]  
*Criticidad:* Configuración.  
*Sale a:* F/data/connected.ts (L2), F/data/source.ts (L3)  
*Entra desde:* F/main.tsx:4

#### `F/app/providers.tsx` · Media
Caché de datos entre pestañas. [F/app/providers.tsx:11]  
*Criticidad:* Frescura.  
*Sale a:* F/api/errors.ts (L3), F/data/context.ts (L4), F/data/source.ts (L5) · *librerías:* @tanstack/react-query (L1), react (L2)  
*Entra desde:* F/app/App.tsx:3 · *pruebas:* 1 (p. ej. frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx:7)

#### `F/app/router.tsx` · Alta
Qué pantalla abre cada dirección. [F/app/router.tsx:16]  
*Criticidad:* Navegación.  
*Sale a:* F/components/layout/AppLayout.tsx (L2), F/features/actividad/ActivityListPage.tsx (L3), F/features/agenda/AgendaPage.tsx (L4), F/features/articulos/ArticulosPage.tsx (L5), F/features/entrenamientos/EntrenamientosPage.tsx (L6), F/features/forma/FormaPage.tsx (L7), F/features/hoy/HoyPage.tsx (L8), F/features/notas/NotasPage.tsx (L9), F/features/nutricion/NutricionPage.tsx (L10), F/features/peso/PesoPage.tsx (L11), F/features/plan/PlanPage.tsx (L12), F/features/resumen/ResumenPage.tsx (L13), F/features/seguimiento/SeguimientoPage.tsx (L14) · *librerías:* react-router (L1)  
*Entra desde:* F/app/App.tsx:4

#### `F/app/tabs.ts` · Media
Lista de pestañas. [F/app/tabs.ts:1]  
*Criticidad:* Menú.  
*Sale a:* nada propio  
*Entra desde:* F/components/layout/AppLayout.tsx:4 · *pruebas:* 1 (p. ej. frontend/tests/integration/app/navegacion.test.tsx:4)

#### `F/components/charts/CategoryChart.tsx` · Baja
Gráfica de barras. [F/components/charts/CategoryChart.tsx:10]  
*Criticidad:* Presentación.  
*Sale a:* F/components/charts/ChartDataTable.tsx (L2), F/components/charts/EChart.tsx (L3), F/components/charts/useEstable.ts (L4), F/components/charts/useVersionTema.ts (L5) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityCharts.tsx:4, F/features/forma/Diario.tsx:4, F/features/resumen/ResumenPage.tsx:2 · *pruebas:* 1 (p. ej. frontend/tests/unit/components/charts/graficas.test.tsx:4)

#### `F/components/charts/ChartDataTable.tsx` · Baja
Tabla alternativa accesible. [F/components/charts/ChartDataTable.tsx:1]  
*Criticidad:* Accesibilidad.  
*Sale a:* nada propio  
*Entra desde:* F/components/charts/CategoryChart.tsx:2, F/components/charts/TimeSeriesChart.tsx:2 · *pruebas:* 1 (p. ej. frontend/tests/unit/components/comunes.test.tsx:5)

#### `F/components/charts/EChart.tsx` · Baja
Envoltorio de la librería de gráficas. [F/components/charts/EChart.tsx:7]  
*Criticidad:* Presentación.  
*Sale a:* F/components/charts/echarts.ts (L2), F/components/charts/useVersionTema.ts (L3) · *librerías:* react (L1)  
*Entra desde:* F/components/charts/CategoryChart.tsx:3, F/components/charts/TimeSeriesChart.tsx:3

#### `F/components/charts/TimeSeriesChart.tsx` · Baja
Gráfica de líneas en el tiempo. [F/components/charts/TimeSeriesChart.tsx:26]  
*Criticidad:* Presentación.  
*Sale a:* F/components/charts/ChartDataTable.tsx (L2), F/components/charts/EChart.tsx (L3), F/components/charts/useEstable.ts (L4), F/components/charts/useVersionTema.ts (L5) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityDetailPage.tsx:3, F/features/forma/Diario.tsx:5, F/features/forma/FormaPage.tsx:2, F/features/forma/UmbralLactato.tsx:2, F/features/forma/Vo2yPrediccion.tsx:2, F/features/hoy/HoyPage.tsx:4, F/features/nutricion/NutricionPage.tsx:3, F/features/peso/WeightCharts.tsx:2 · *pruebas:* 1 (p. ej. frontend/tests/unit/components/charts/graficas.test.tsx:5)

#### `F/components/charts/echarts.ts` · Baja
Carga solo lo usado de ECharts. [F/components/charts/echarts.ts:1]  
*Criticidad:* Rendimiento.  
*Sale a:* nada propio · *librerías:* echarts (L2)  
*Entra desde:* F/components/charts/EChart.tsx:2

#### `F/components/charts/useEstable.ts` · Baja
Evita redibujar sin cambios. [F/components/charts/useEstable.ts:3-6]  
*Criticidad:* Rendimiento.  
*Sale a:* nada propio · *librerías:* react (L1)  
*Entra desde:* F/components/charts/CategoryChart.tsx:4, F/components/charts/TimeSeriesChart.tsx:4

#### `F/components/charts/useVersionTema.ts` · Baja
Repinta al cambiar de tema. [F/components/charts/useVersionTema.ts:3]  
*Criticidad:* Presentación.  
*Sale a:* nada propio · *librerías:* react (L1)  
*Entra desde:* F/components/charts/CategoryChart.tsx:5, F/components/charts/EChart.tsx:3, F/components/charts/TimeSeriesChart.tsx:5

#### `F/components/common/AlEntrarEnPantalla.tsx` · Baja
Dibuja al acercarse. [F/components/common/AlEntrarEnPantalla.tsx:3]  
*Criticidad:* Rendimiento.  
*Sale a:* nada propio · *librerías:* react (L1)  
*Entra desde:* F/features/hoy/HoyPage.tsx:5

#### `F/components/common/Card.tsx` · Media
Tarjeta común. [F/components/common/Card.tsx:4]  
*Criticidad:* La usan casi todas las pantallas.  
*Sale a:* F/utils/cn.ts (L2) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityCharts.tsx:5, F/features/actividad/ActivityComparison.tsx:7, F/features/actividad/ActivityDetailPage.tsx:4, F/features/actividad/ActivityListPage.tsx:3, F/features/agenda/AgendaPage.tsx:3, F/features/articulos/ArticulosPage.tsx:4, F/features/entrenamientos/EntrenamientosPage.tsx:4, F/features/entrenamientos/Pendientes.tsx:4, F/features/entrenamientos/RevisionSesion.tsx:5, F/features/fichas/FichaSesion.tsx:2, F/features/forma/Diario.tsx:6, F/features/forma/FormaPage.tsx:3, F/features/forma/Marcas.tsx:3, F/features/forma/TarjetasGarmin.tsx:2, F/features/forma/UmbralLactato.tsx:3, F/features/forma/Vo2yPrediccion.tsx:3, F/features/hoy/HoyPage.tsx:6, F/features/hoy/PasosHoy.tsx:2, F/features/hoy/Recalcular.tsx:4, F/features/hoy/Recuperacion.tsx:3, F/features/hoy/SemanaActual.tsx:3, F/features/notas/NotasPage.tsx:5, F/features/nutricion/NutricionPage.tsx:4, F/features/peso/PesoPage.tsx:3, F/features/peso/WeightCharts.tsx:3, F/features/plan/Calendario.tsx:3, F/features/plan/Cumplimiento.tsx:2, F/features/plan/PlanPage.tsx:3, F/features/resumen/ResumenPage.tsx:3, F/features/seguimiento/Datos.tsx:5, F/features/seguimiento/RegistroDia.tsx:3, F/features/seguimiento/SeguimientoPage.tsx:5, F/features/seguimiento/Semanas.tsx:2, F/features/seguimiento/Simulador.tsx:2

#### `F/components/common/ConfirmDialog.tsx` · Media
Pide confirmación antes de borrar. [F/components/common/ConfirmDialog.tsx:13]  
*Criticidad:* Evita borrados accidentales.  
*Sale a:* F/components/ui/button.tsx (L2) · *librerías:* @radix-ui/react-dialog (L1)  
*Entra desde:* F/features/entrenamientos/RevisionSesion.tsx:6, F/features/notas/NotasPage.tsx:6, F/features/nutricion/MealCalendar.tsx:6 · *pruebas:* 1 (p. ej. frontend/tests/unit/components/comunes.test.tsx:6)

#### `F/components/common/Drawer.tsx` · Baja
Panel lateral de fichas. [F/components/common/Drawer.tsx:6]  
*Criticidad:* Presentación.  
*Sale a:* F/components/ui/button.tsx (L4) · *librerías:* @radix-ui/react-dialog (L1), lucide-react (L2), react (L3)  
*Entra desde:* F/features/actividad/ActivityComparison.tsx:8, F/features/actividad/ActivityDetailPage.tsx:5, F/features/fichas/FichaSesion.tsx:3

#### `F/components/common/Field.tsx` · Baja
Campos de formulario. [F/components/common/Field.tsx:6]  
*Criticidad:* Presentación.  
*Sale a:* F/utils/cn.ts (L2) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityComparison.tsx:9, F/features/actividad/ActivityListPage.tsx:4, F/features/entrenamientos/EditorPasos.tsx:2, F/features/entrenamientos/EntrenamientosPage.tsx:5, F/features/entrenamientos/RevisionSesion.tsx:7, F/features/notas/NotasPage.tsx:7, F/features/notas/NoteForm.tsx:2, F/features/nutricion/MealCalendar.tsx:7, F/features/nutricion/MealForm.tsx:2, F/features/seguimiento/RegistroDia.tsx:4, F/features/seguimiento/Simulador.tsx:3

#### `F/components/common/KpiCard.tsx` · Baja
Indicador con mini gráfica. [F/components/common/KpiCard.tsx:17]  
*Criticidad:* Presentación.  
*Sale a:* F/utils/cn.ts (L2) · *librerías:* react (L1)  
*Entra desde:* F/features/hoy/KpiRow.tsx:3

#### `F/components/common/MetricCard.tsx` · Baja
Cifra con etiqueta. [F/components/common/MetricCard.tsx:4]  
*Criticidad:* Presentación.  
*Sale a:* F/utils/cn.ts (L2) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityDetailPage.tsx:6, F/features/actividad/ActivityListPage.tsx:5, F/features/forma/TarjetasGarmin.tsx:3, F/features/hoy/HoyPage.tsx:7, F/features/hoy/PasosHoy.tsx:3, F/features/nutricion/CalendarioDietas.tsx:4, F/features/nutricion/NutricionPage.tsx:5, F/features/plan/PlanPage.tsx:4, F/features/resumen/ResumenPage.tsx:4 · *pruebas:* 2 (p. ej. frontend/tests/unit/components/comunes.test.tsx:7)

#### `F/components/common/QueryView.tsx` · Media
Cargando y error comunes. [F/components/common/QueryView.tsx:6]  
*Criticidad:* Muchas pestañas lo usan.  
*Sale a:* F/api/types.ts (L4), F/components/common/States.tsx (L2), F/data/queries.ts (L3) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityListPage.tsx:6, F/features/agenda/AgendaPage.tsx:4, F/features/articulos/ArticulosPage.tsx:5, F/features/forma/FormaPage.tsx:4, F/features/hoy/HoyPage.tsx:8, F/features/nutricion/NutricionPage.tsx:6, F/features/peso/PesoPage.tsx:4, F/features/plan/PlanPage.tsx:5, F/features/resumen/ResumenPage.tsx:5, F/features/seguimiento/SeguimientoPage.tsx:6

#### `F/components/common/States.tsx` · Media
Estados vacío, error y carga. [F/components/common/States.tsx:5]  
*Criticidad:* Transversal.  
*Sale a:* F/api/errors.ts (L2), F/components/ui/button.tsx (L3) · *librerías:* react (L1)  
*Entra desde:* F/components/common/QueryView.tsx:2, F/features/actividad/ActivityCharts.tsx:6, F/features/actividad/ActivityComparison.tsx:10, F/features/actividad/ActivityListPage.tsx:7, F/features/agenda/AgendaPage.tsx:5, F/features/articulos/ArticulosPage.tsx:6, F/features/entrenamientos/EntrenamientosPage.tsx:6, F/features/forma/Marcas.tsx:4, F/features/notas/NotasPage.tsx:8, F/features/nutricion/CalendarioDietas.tsx:5, F/features/nutricion/MealCalendar.tsx:8, F/features/nutricion/NutricionPage.tsx:7, F/features/peso/PesoPage.tsx:5, F/features/peso/WeightCharts.tsx:4, F/features/plan/Cumplimiento.tsx:4, F/features/resumen/ResumenPage.tsx:6, F/features/seguimiento/SeguimientoPage.tsx:7 · *pruebas:* 1 (p. ej. frontend/tests/unit/components/comunes.test.tsx:8)

#### `F/components/common/StatusIndicator.tsx` · Baja
Estado con color y texto. [F/components/common/StatusIndicator.tsx:8]  
*Criticidad:* Accesibilidad.  
*Sale a:* F/utils/cn.ts (L1)  
*Entra desde:* F/features/hoy/Recuperacion.tsx:4 · *pruebas:* 1 (p. ej. frontend/tests/unit/components/estados.test.tsx:4)

#### `F/components/common/Steps.tsx` · Baja
Pasos de una sesión. [F/components/common/Steps.tsx:1]  
*Criticidad:* Presentación.  
*Sale a:* nada propio  
*Entra desde:* F/features/fichas/FichaSesion.tsx:4, F/features/hoy/HoyPage.tsx:9, F/features/nutricion/CalendarioDietas.tsx:6

#### `F/components/common/Table.tsx` · Baja
Tabla con desplazamiento propio. [F/components/common/Table.tsx:4]  
*Criticidad:* Presentación.  
*Sale a:* F/utils/cn.ts (L2) · *librerías:* react (L1)  
*Entra desde:* F/features/actividad/ActivityDetailPage.tsx:7, F/features/fichas/FichaSesion.tsx:5, F/features/forma/Diario.tsx:7, F/features/forma/Marcas.tsx:5, F/features/forma/Vo2yPrediccion.tsx:4, F/features/nutricion/NutricionPage.tsx:8, F/features/peso/PesoPage.tsx:6, F/features/plan/Cumplimiento.tsx:3, F/features/seguimiento/Semanas.tsx:3, F/features/seguimiento/Simulador.tsx:4

#### `F/components/layout/AppLayout.tsx` · Alta
Marco: menú, cabecera y estado. [F/components/layout/AppLayout.tsx:46]  
*Criticidad:* Envuelve toda la web.  
*Sale a:* F/app/tabs.ts (L4), F/components/layout/SyncButton.tsx (L10), F/components/layout/iconos.ts (L9), F/components/layout/useTheme.ts (L11), F/data/queries.ts (L5), F/features/fichas/Fichas.tsx (L8), F/utils/cn.ts (L6), F/utils/format.ts (L7) · *librerías:* lucide-react (L1), react (L2), react-router (L3)  
*Entra desde:* F/app/router.tsx:2

#### `F/components/layout/SyncButton.tsx` · Media
Botón «Sincronizar Garmin». [F/components/layout/SyncButton.tsx:7]  
*Criticidad:* Lanza la sincronización.  
*Sale a:* F/api/errors.ts (L3), F/data/context.ts (L4), F/utils/cn.ts (L5) · *librerías:* @tanstack/react-query (L1), lucide-react (L2)  
*Entra desde:* F/components/layout/AppLayout.tsx:10

#### `F/components/layout/iconos.ts` · Baja
Icono de cada sección. [F/components/layout/iconos.ts:17]  
*Criticidad:* Presentación.  
*Sale a:* nada propio · *librerías:* lucide-react (L15)  
*Entra desde:* F/components/layout/AppLayout.tsx:9

#### `F/components/layout/useTheme.ts` · Baja
Tema claro u oscuro. [F/components/layout/useTheme.ts:16]  
*Criticidad:* Preferencia.  
*Sale a:* nada propio · *librerías:* react (L1)  
*Entra desde:* F/components/layout/AppLayout.tsx:11

#### `F/components/ui/button.tsx` · Baja
Botón común. [F/components/ui/button.tsx:19]  
*Criticidad:* Presentación.  
*Sale a:* F/utils/cn.ts (L4) · *librerías:* @radix-ui/react-slot (L1), class-variance-authority (L2), react (L3)  
*Entra desde:* F/components/common/ConfirmDialog.tsx:2, F/components/common/Drawer.tsx:4, F/components/common/States.tsx:3, F/features/actividad/ActivityCharts.tsx:7, F/features/actividad/ActivityComparison.tsx:11, F/features/actividad/ActivityListPage.tsx:8, F/features/agenda/AgendaPage.tsx:6, F/features/articulos/ArticulosPage.tsx:7, F/features/entrenamientos/EditorPasos.tsx:3, F/features/entrenamientos/EntrenamientosPage.tsx:7, F/features/entrenamientos/Pendientes.tsx:5, F/features/entrenamientos/RevisionSesion.tsx:8, F/features/fichas/FichaSesion.tsx:6, F/features/forma/Diario.tsx:8, F/features/forma/Marcas.tsx:6, F/features/hoy/HoyPage.tsx:10, F/features/hoy/Recalcular.tsx:5, F/features/notas/NotasPage.tsx:9, F/features/notas/NoteForm.tsx:3, F/features/nutricion/CalendarioDietas.tsx:7, F/features/nutricion/MealCalendar.tsx:9, F/features/nutricion/MealForm.tsx:3, F/features/plan/Calendario.tsx:4, F/features/plan/SincronizarPlan.tsx:6, F/features/seguimiento/Datos.tsx:6, F/features/seguimiento/RegistroDia.tsx:5

#### `F/data/connected.ts` · Alta
Traduce cada acción de la web a una llamada de la API. [F/data/connected.ts:7]  
*Criticidad:* Única fuente de datos.  
*Sale a:* F/api/client.ts (L1), F/api/types.ts (L2), F/data/source.ts (L3)  
*Entra desde:* F/app/config.ts:2 · *pruebas:* 2 (p. ej. frontend/tests/integration/api/errores.test.ts:4)

#### `F/data/context.ts` · Media
Reparte la fuente de datos. [F/data/context.ts:4]  
*Criticidad:* Cableado.  
*Sale a:* F/data/source.ts (L2) · *librerías:* react (L1)  
*Entra desde:* F/app/providers.tsx:4, F/components/layout/SyncButton.tsx:4, F/data/queries.ts:3, F/features/actividad/ActivityComparison.tsx:12, F/features/hoy/Recalcular.tsx:6, F/features/notas/NotasPage.tsx:10, F/features/nutricion/MealCalendar.tsx:10, F/features/seguimiento/Datos.tsx:7, F/features/seguimiento/SeguimientoPage.tsx:8

#### `F/data/queries.ts` · Media
Lecturas comunes. [F/data/queries.ts:5]  
*Criticidad:* Cableado.  
*Sale a:* F/api/queryKeys.ts (L2), F/data/context.ts (L3) · *librerías:* @tanstack/react-query (L1)  
*Entra desde:* F/components/common/QueryView.tsx:3, F/components/layout/AppLayout.tsx:5, F/features/actividad/ActivityDetailPage.tsx:9, F/features/entrenamientos/RevisionSesion.tsx:9, F/features/fichas/Fichas.tsx:3

#### `F/data/source.ts` · Media
Contrato entre pantallas y API. [F/data/source.ts:1]  
*Criticidad:* Cableado.  
*Sale a:* F/api/types.ts (L16)  
*Entra desde:* F/api/mutations.ts:2, F/app/App.tsx:2, F/app/config.ts:3, F/app/providers.tsx:5, F/data/connected.ts:3, F/data/context.ts:2 · *pruebas:* 1 (p. ej. F/test/render.tsx:6)

#### `F/main.tsx` · Alta
Arranca la web. [F/main.tsx:17]  
*Criticidad:* Punto de entrada.  
*Sale a:* F/app/App.tsx (L3), F/app/config.ts (L4), F/styles/theme.css (L5) · *librerías:* react (L1), react-dom (L2)  
*Entra desde:* ningún import de producto

#### `F/styles/theme.css` · Baja
Estilos y tipografía. [F/styles/theme.css:4]  
*Criticidad:* Presentación.  
*Sale a:* F/styles/tokens.css (L2) · *librerías:* tailwindcss (L1)  
*Entra desde:* F/main.tsx:5

#### `F/styles/tokens.css` · Baja
Colores y medidas de los dos temas. [F/styles/tokens.css:1]  
*Criticidad:* Presentación.  
*Sale a:* nada propio  
*Entra desde:* F/styles/theme.css:2

#### `F/utils/cn.ts` · Baja
Une clases CSS. [F/utils/cn.ts:4]  
*Criticidad:* Trivial.  
*Sale a:* nada propio · *librerías:* clsx (L1), tailwind-merge (L2)  
*Entra desde:* F/components/common/Card.tsx:2, F/components/common/Field.tsx:2, F/components/common/KpiCard.tsx:2, F/components/common/MetricCard.tsx:2, F/components/common/StatusIndicator.tsx:1, F/components/common/Table.tsx:2, F/components/layout/AppLayout.tsx:6, F/components/layout/SyncButton.tsx:5, F/components/ui/button.tsx:4, F/features/actividad/ActivityListPage.tsx:10, F/features/hoy/Recalcular.tsx:7, F/features/hoy/SemanaActual.tsx:5, F/features/nutricion/CalendarioDietas.tsx:8, F/features/plan/Calendario.tsx:9

#### `F/utils/dates.ts` · Media
Fechas del dispositivo para decidir qué enseñar. [F/utils/dates.ts:1]  
*Criticidad:* «Hoy» depende de ello.  
*Sale a:* nada propio  
*Entra desde:* F/features/actividad/ActivityCharts.tsx:9, F/features/agenda/AgendaPage.tsx:9, F/features/articulos/ArticulosPage.tsx:9, F/features/forma/Diario.tsx:9, F/features/forma/TarjetasGarmin.tsx:4, F/features/hoy/HoyPage.tsx:13, F/features/hoy/SemanaActual.tsx:6, F/features/notas/NotasPage.tsx:11, F/features/nutricion/CalendarioDietas.tsx:9, F/features/nutricion/MealCalendar.tsx:11, F/features/nutricion/NutricionPage.tsx:9, F/features/peso/WeightCharts.tsx:5, F/features/plan/Calendario.tsx:7, F/features/plan/PlanPage.tsx:6, F/features/resumen/ResumenPage.tsx:7, F/features/seguimiento/SeguimientoPage.tsx:9 · *pruebas:* 2 (p. ej. frontend/tests/integration/features/apuntes.test.tsx:7)

#### `F/utils/format.ts` · Media
Decimales con coma y fechas. [F/utils/format.ts:1]  
*Criticidad:* Transversal.  
*Sale a:* nada propio  
*Entra desde:* F/components/layout/AppLayout.tsx:7, F/features/actividad/ActivityCharts.tsx:10, F/features/actividad/ActivityComparison.tsx:13, F/features/actividad/ActivityDetailPage.tsx:8, F/features/actividad/ActivityListPage.tsx:11, F/features/agenda/AgendaPage.tsx:10, F/features/articulos/ArticulosPage.tsx:10, F/features/entrenamientos/EntrenamientosPage.tsx:8, F/features/entrenamientos/Pendientes.tsx:6, F/features/entrenamientos/RevisionSesion.tsx:10, F/features/fichas/FichaSesion.tsx:9, F/features/forma/Diario.tsx:10, F/features/forma/FormaPage.tsx:5, F/features/forma/Marcas.tsx:8, F/features/forma/TarjetasGarmin.tsx:5, F/features/forma/UmbralLactato.tsx:4, F/features/forma/Vo2yPrediccion.tsx:5, F/features/hoy/HoyPage.tsx:14, F/features/hoy/KpiRow.tsx:4, F/features/hoy/PasosHoy.tsx:4, F/features/hoy/Recalcular.tsx:8, F/features/hoy/Recuperacion.tsx:5, F/features/hoy/SemanaActual.tsx:7, F/features/notas/NotasPage.tsx:12, F/features/nutricion/MealCalendar.tsx:12, F/features/nutricion/NutricionPage.tsx:10, F/features/peso/PesoPage.tsx:7, F/features/peso/WeightCharts.tsx:6, F/features/plan/Calendario.tsx:8, F/features/plan/Cumplimiento.tsx:5, F/features/plan/PlanPage.tsx:7, F/features/resumen/ResumenPage.tsx:8, F/features/seguimiento/Semanas.tsx:4

#### `F/vite-env.d.ts` · Baja
Tipos del compilador. [F/vite-env.d.ts:1]  
*Criticidad:* Sin lógica.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

### 4.11 Web: pantallas

#### `F/features/actividad/ActivityCharts.tsx` · Baja
Volumen, reparto y calendario de actividad. [F/features/actividad/ActivityCharts.tsx:1]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L3), F/components/charts/CategoryChart.tsx (L4), F/components/common/Card.tsx (L5), F/components/common/States.tsx (L6), F/components/ui/button.tsx (L7), F/features/actividad/hooks/filtros.ts (L11), F/features/fichas/useFicha.ts (L8), F/utils/dates.ts (L9), F/utils/format.ts (L10) · *librerías:* react (L2)  
*Entra desde:* F/features/actividad/ActivityListPage.tsx:12

#### `F/features/actividad/ActivityComparison.tsx` · Baja
Comparar dos entrenamientos. [F/features/actividad/ActivityComparison.tsx:1-2]  
*Criticidad:* Opcional.  
*Sale a:* F/api/queryKeys.ts (L5), F/api/types.ts (L6), F/components/common/Card.tsx (L7), F/components/common/Drawer.tsx (L8), F/components/common/Field.tsx (L9), F/components/common/States.tsx (L10), F/components/ui/button.tsx (L11), F/data/context.ts (L12), F/features/actividad/hooks/filtros.ts (L14), F/utils/format.ts (L13) · *librerías:* @tanstack/react-query (L3), react (L4)  
*Entra desde:* F/features/actividad/ActivityListPage.tsx:13

#### `F/features/actividad/ActivityDetailPage.tsx` · Media
Ficha de una actividad. [F/features/actividad/ActivityDetailPage.tsx:1]  
*Criticidad:* Consulta habitual.  
*Sale a:* F/api/types.ts (L2), F/components/charts/TimeSeriesChart.tsx (L3), F/components/common/Card.tsx (L4), F/components/common/Drawer.tsx (L5), F/components/common/MetricCard.tsx (L6), F/components/common/Table.tsx (L7), F/data/queries.ts (L9), F/features/actividad/hooks/filtros.ts (L10), F/utils/format.ts (L8)  
*Entra desde:* F/features/fichas/Fichas.tsx:2

#### `F/features/actividad/ActivityListPage.tsx` · Media
Lista filtrable de actividades. [F/features/actividad/ActivityListPage.tsx:24]  
*Criticidad:* Pestaña Actividad.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/Field.tsx (L4), F/components/common/MetricCard.tsx (L5), F/components/common/QueryView.tsx (L6), F/components/common/States.tsx (L7), F/components/ui/button.tsx (L8), F/features/actividad/ActivityCharts.tsx (L12), F/features/actividad/ActivityComparison.tsx (L13), F/features/actividad/hooks/filtros.ts (L14), F/features/actividad/hooks/seleccion.ts (L15), F/features/fichas/useFicha.ts (L9), F/utils/cn.ts (L10), F/utils/format.ts (L11) · *librerías:* react (L1)  
*Entra desde:* F/app/router.tsx:3

#### `F/features/actividad/hooks/filtros.ts` · Baja
Filtros y orden. [F/features/actividad/hooks/filtros.ts:1]  
*Criticidad:* Presentación.  
*Sale a:* F/api/types.ts (L2)  
*Entra desde:* F/features/actividad/ActivityCharts.tsx:11, F/features/actividad/ActivityComparison.tsx:14, F/features/actividad/ActivityDetailPage.tsx:10, F/features/actividad/ActivityListPage.tsx:14 · *pruebas:* 1 (p. ej. frontend/tests/unit/features/actividad/filtros.test.ts:3)

#### `F/features/actividad/hooks/seleccion.ts` · Baja
Qué se puede marcar para comparar. [F/features/actividad/hooks/seleccion.ts:1]  
*Criticidad:* Presentación.  
*Sale a:* F/api/types.ts (L2)  
*Entra desde:* F/features/actividad/ActivityListPage.tsx:15

#### `F/features/agenda/AgendaPage.tsx` · Media
Pestaña Agenda. [F/features/agenda/AgendaPage.tsx:14]  
*Criticidad:* Consulta del plan.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/QueryView.tsx (L4), F/components/common/States.tsx (L5), F/components/ui/button.tsx (L6), F/features/fichas/useFicha.ts (L7), F/features/plan/dia.ts (L8), F/utils/dates.ts (L9), F/utils/format.ts (L10) · *librerías:* react (L1)  
*Entra desde:* F/app/router.tsx:4

#### `F/features/articulos/ArticulosPage.tsx` · Baja
Pestaña Artículos. [F/features/articulos/ArticulosPage.tsx:1]  
*Criticidad:* Lectura.  
*Sale a:* F/api/types.ts (L3), F/components/common/Card.tsx (L4), F/components/common/QueryView.tsx (L5), F/components/common/States.tsx (L6), F/components/ui/button.tsx (L7), F/features/fichas/useFicha.ts (L8), F/utils/dates.ts (L9), F/utils/format.ts (L10) · *librerías:* react-router (L2)  
*Entra desde:* F/app/router.tsx:5

#### `F/features/entrenamientos/EditorPasos.tsx` · Media
Corregir pasos antes de subir. [F/features/entrenamientos/EditorPasos.tsx:1]  
*Criticidad:* Lo corregido va a Garmin.  
*Sale a:* F/components/common/Field.tsx (L2), F/components/ui/button.tsx (L3), F/features/entrenamientos/api.ts (L4), F/features/entrenamientos/pasos.ts (L5)  
*Entra desde:* F/features/entrenamientos/RevisionSesion.tsx:12

#### `F/features/entrenamientos/EntrenamientosPage.tsx` · Media
Cargar el PDF y elegir sesiones. [F/features/entrenamientos/EntrenamientosPage.tsx:1]  
*Criticidad:* Inicio de una subida.  
*Sale a:* F/api/errors.ts (L3), F/components/common/Card.tsx (L4), F/components/common/Field.tsx (L5), F/components/common/States.tsx (L6), F/components/ui/button.tsx (L7), F/features/entrenamientos/Pendientes.tsx (L18), F/features/entrenamientos/RevisionSesion.tsx (L19), F/features/entrenamientos/api.ts (L16), F/features/entrenamientos/pasos.ts (L17), F/features/entrenamientos/usePublicaciones.ts (L20), F/utils/format.ts (L8) · *librerías:* react (L2)  
*Entra desde:* F/app/router.tsx:6 · *pruebas:* 1 (p. ej. frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx:16)

#### `F/features/entrenamientos/Pendientes.tsx` · Media
Subidas sin resolver. [F/features/entrenamientos/Pendientes.tsx:1]  
*Criticidad:* Evita duplicados.  
*Sale a:* F/api/errors.ts (L3), F/components/common/Card.tsx (L4), F/components/ui/button.tsx (L5), F/features/entrenamientos/api.ts (L7), F/features/entrenamientos/usePublicaciones.ts (L8), F/utils/format.ts (L6) · *librerías:* react (L2)  
*Entra desde:* F/features/entrenamientos/EntrenamientosPage.tsx:18

#### `F/features/entrenamientos/RevisionSesion.tsx` · Alta
Revisar y confirmar la creación en Garmin. [F/features/entrenamientos/RevisionSesion.tsx:1]  
*Criticidad:* Punto de confirmación de escritura externa.  
*Sale a:* F/api/errors.ts (L4), F/components/common/Card.tsx (L5), F/components/common/ConfirmDialog.tsx (L6), F/components/common/Field.tsx (L7), F/components/ui/button.tsx (L8), F/data/queries.ts (L9), F/features/entrenamientos/EditorPasos.tsx (L12), F/features/entrenamientos/api.ts (L11), F/features/entrenamientos/pasos.ts (L13), F/features/entrenamientos/usePublicaciones.ts (L14), F/utils/format.ts (L10) · *librerías:* react (L2), react-router (L3)  
*Entra desde:* F/features/entrenamientos/EntrenamientosPage.tsx:19

#### `F/features/entrenamientos/api.ts` · Media
Llamadas de Entrenamientos. [F/features/entrenamientos/api.ts:1]  
*Criticidad:* Envía el PDF a la API local.  
*Sale a:* F/api/client.ts (L2)  
*Entra desde:* F/features/entrenamientos/EditorPasos.tsx:4, F/features/entrenamientos/EntrenamientosPage.tsx:16, F/features/entrenamientos/Pendientes.tsx:7, F/features/entrenamientos/RevisionSesion.tsx:11, F/features/entrenamientos/pasos.ts:2, F/features/entrenamientos/usePublicaciones.ts:5 · *pruebas:* 1 (p. ej. frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx:15)

#### `F/features/entrenamientos/pasos.ts` · Baja
Formato de los pasos. [F/features/entrenamientos/pasos.ts:1]  
*Criticidad:* Valida el servidor.  
*Sale a:* F/features/entrenamientos/api.ts (L2)  
*Entra desde:* F/features/entrenamientos/EditorPasos.tsx:5, F/features/entrenamientos/EntrenamientosPage.tsx:17, F/features/entrenamientos/RevisionSesion.tsx:13, F/features/fichas/FichaSesion.tsx:7 · *pruebas:* 1 (p. ej. frontend/tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx:17)

#### `F/features/entrenamientos/usePublicaciones.ts` · Media
Estado de las publicaciones. [F/features/entrenamientos/usePublicaciones.ts:1]  
*Criticidad:* Solo recarga.  
*Sale a:* F/api/queryKeys.ts (L4), F/features/entrenamientos/api.ts (L5) · *librerías:* @tanstack/react-query (L2), react (L3)  
*Entra desde:* F/features/entrenamientos/EntrenamientosPage.tsx:20, F/features/entrenamientos/Pendientes.tsx:8, F/features/entrenamientos/RevisionSesion.tsx:14

#### `F/features/fichas/FichaSesion.tsx` · Media
Ficha de una sesión del plan. [F/features/fichas/FichaSesion.tsx:33]  
*Criticidad:* Qué hacer hoy.  
*Sale a:* F/api/types.ts (L1), F/components/common/Card.tsx (L2), F/components/common/Drawer.tsx (L3), F/components/common/Steps.tsx (L4), F/components/common/Table.tsx (L5), F/components/ui/button.tsx (L6), F/features/entrenamientos/pasos.ts (L7), F/features/fichas/useFicha.ts (L10), F/features/plan/dia.ts (L8), F/utils/format.ts (L9)  
*Entra desde:* F/features/fichas/Fichas.tsx:4

#### `F/features/fichas/Fichas.tsx` · Baja
Abre fichas desde cualquier pestaña. [F/features/fichas/Fichas.tsx:1]  
*Criticidad:* Navegación.  
*Sale a:* F/data/queries.ts (L3), F/features/actividad/ActivityDetailPage.tsx (L2), F/features/fichas/FichaSesion.tsx (L4), F/features/fichas/useFicha.ts (L5)  
*Entra desde:* F/components/layout/AppLayout.tsx:8

#### `F/features/fichas/useFicha.ts` · Baja
La ficha abierta va en la dirección. [F/features/fichas/useFicha.ts:11-14]  
*Criticidad:* Navegación.  
*Sale a:* nada propio · *librerías:* react-router (L1)  
*Entra desde:* F/features/actividad/ActivityCharts.tsx:8, F/features/actividad/ActivityListPage.tsx:9, F/features/agenda/AgendaPage.tsx:7, F/features/articulos/ArticulosPage.tsx:8, F/features/fichas/FichaSesion.tsx:10, F/features/fichas/Fichas.tsx:5, F/features/forma/Marcas.tsx:7, F/features/hoy/HoyPage.tsx:11, F/features/hoy/SemanaActual.tsx:4, F/features/plan/Calendario.tsx:5

#### `F/features/forma/Diario.tsx` · Baja
Recuperación, pasos y calorías de 30 días. [F/features/forma/Diario.tsx:1]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L3), F/components/charts/CategoryChart.tsx (L4), F/components/charts/TimeSeriesChart.tsx (L5), F/components/common/Card.tsx (L6), F/components/common/Table.tsx (L7), F/components/ui/button.tsx (L8), F/utils/dates.ts (L9), F/utils/format.ts (L10) · *librerías:* react (L2)  
*Entra desde:* F/features/forma/FormaPage.tsx:6

#### `F/features/forma/FormaPage.tsx` · Media
Pestaña Forma. [F/features/forma/FormaPage.tsx:68]  
*Criticidad:* Informativo principal.  
*Sale a:* F/api/types.ts (L1), F/components/charts/TimeSeriesChart.tsx (L2), F/components/common/Card.tsx (L3), F/components/common/QueryView.tsx (L4), F/features/forma/Diario.tsx (L6), F/features/forma/Marcas.tsx (L7), F/features/forma/TarjetasGarmin.tsx (L8), F/features/forma/UmbralLactato.tsx (L9), F/features/forma/Vo2yPrediccion.tsx (L10), F/utils/format.ts (L5)  
*Entra desde:* F/app/router.tsx:7

#### `F/features/forma/Marcas.tsx` · Baja
Marcas personales. [F/features/forma/Marcas.tsx:12]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/States.tsx (L4), F/components/common/Table.tsx (L5), F/components/ui/button.tsx (L6), F/features/fichas/useFicha.ts (L7), F/utils/format.ts (L8) · *librerías:* react (L1)  
*Entra desde:* F/features/forma/FormaPage.tsx:7

#### `F/features/forma/TarjetasGarmin.tsx` · Baja
Zapatillas y estado de entrenamiento. [F/features/forma/TarjetasGarmin.tsx:69]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L1), F/components/common/Card.tsx (L2), F/components/common/MetricCard.tsx (L3), F/utils/dates.ts (L4), F/utils/format.ts (L5)  
*Entra desde:* F/features/forma/FormaPage.tsx:8

#### `F/features/forma/UmbralLactato.tsx` · Baja
Umbral de lactato. [F/features/forma/UmbralLactato.tsx:36]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L1), F/components/charts/TimeSeriesChart.tsx (L2), F/components/common/Card.tsx (L3), F/utils/format.ts (L4)  
*Entra desde:* F/features/forma/FormaPage.tsx:9

#### `F/features/forma/Vo2yPrediccion.tsx` · Baja
VO2 máx. y predicciones. [F/features/forma/Vo2yPrediccion.tsx:19]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L1), F/components/charts/TimeSeriesChart.tsx (L2), F/components/common/Card.tsx (L3), F/components/common/Table.tsx (L4), F/utils/format.ts (L5)  
*Entra desde:* F/features/forma/FormaPage.tsx:10

#### `F/features/hoy/HoyPage.tsx` · Alta
Pantalla de inicio. [F/features/hoy/HoyPage.tsx:25]  
*Criticidad:* Lo primero que ve el usuario.  
*Sale a:* F/api/types.ts (L3), F/components/charts/TimeSeriesChart.tsx (L4), F/components/common/AlEntrarEnPantalla.tsx (L5), F/components/common/Card.tsx (L6), F/components/common/MetricCard.tsx (L7), F/components/common/QueryView.tsx (L8), F/components/common/Steps.tsx (L9), F/components/ui/button.tsx (L10), F/features/fichas/useFicha.ts (L11), F/features/hoy/KpiRow.tsx (L15), F/features/hoy/PasosHoy.tsx (L16), F/features/hoy/Recalcular.tsx (L17), F/features/hoy/Recuperacion.tsx (L18), F/features/hoy/SemanaActual.tsx (L19), F/features/plan/dia.ts (L12), F/utils/dates.ts (L13), F/utils/format.ts (L14) · *librerías:* lucide-react (L1), react-router (L2)  
*Entra desde:* F/app/router.tsx:8

#### `F/features/hoy/KpiRow.tsx` · Baja
Seis indicadores. [F/features/hoy/KpiRow.tsx:22]  
*Criticidad:* Presentación.  
*Sale a:* F/api/types.ts (L2), F/components/common/KpiCard.tsx (L3), F/utils/format.ts (L4) · *librerías:* lucide-react (L1)  
*Entra desde:* F/features/hoy/HoyPage.tsx:15

#### `F/features/hoy/PasosHoy.tsx` · Baja
Pasos andados. [F/features/hoy/PasosHoy.tsx:6]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L1), F/components/common/Card.tsx (L2), F/components/common/MetricCard.tsx (L3), F/utils/format.ts (L4)  
*Entra desde:* F/features/hoy/HoyPage.tsx:16

#### `F/features/hoy/Recalcular.tsx` · Alta
Botón que propone y aplica el recálculo. [F/features/hoy/Recalcular.tsx:10]  
*Criticidad:* Cambia plan y Garmin.  
*Sale a:* F/api/errors.ts (L3), F/components/common/Card.tsx (L4), F/components/ui/button.tsx (L5), F/data/context.ts (L6), F/utils/cn.ts (L7), F/utils/format.ts (L8) · *librerías:* @tanstack/react-query (L1), lucide-react (L2)  
*Entra desde:* F/features/hoy/HoyPage.tsx:17

#### `F/features/hoy/Recuperacion.tsx` · Media
Veredicto de recuperación. [F/features/hoy/Recuperacion.tsx:21]  
*Criticidad:* Orientación de salud.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/StatusIndicator.tsx (L4), F/utils/format.ts (L5) · *librerías:* react (L1)  
*Entra desde:* F/features/hoy/HoyPage.tsx:18

#### `F/features/hoy/SemanaActual.tsx` · Media
La semana en curso. [F/features/hoy/SemanaActual.tsx:25]  
*Criticidad:* Seguimiento del plan.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/features/fichas/useFicha.ts (L4), F/utils/cn.ts (L5), F/utils/dates.ts (L6), F/utils/format.ts (L7) · *librerías:* lucide-react (L1)  
*Entra desde:* F/features/hoy/HoyPage.tsx:19

#### `F/features/notas/NotasPage.tsx` · Media
Pestaña Notas. [F/features/notas/NotasPage.tsx:60]  
*Criticidad:* Datos del usuario.  
*Sale a:* F/api/mutations.ts (L2), F/api/queryKeys.ts (L3), F/api/types.ts (L4), F/components/common/Card.tsx (L5), F/components/common/ConfirmDialog.tsx (L6), F/components/common/Field.tsx (L7), F/components/common/States.tsx (L8), F/components/ui/button.tsx (L9), F/data/context.ts (L10), F/features/notas/NoteForm.tsx (L14), F/features/notas/agrupar.ts (L13), F/utils/dates.ts (L11), F/utils/format.ts (L12) · *librerías:* react (L1)  
*Entra desde:* F/app/router.tsx:9

#### `F/features/notas/NoteForm.tsx` · Media
Escribir una nota sin perder el texto. [F/features/notas/NoteForm.tsx:8]  
*Criticidad:* Datos del usuario.  
*Sale a:* F/components/common/Field.tsx (L2), F/components/ui/button.tsx (L3) · *librerías:* react (L1)  
*Entra desde:* F/features/notas/NotasPage.tsx:14

#### `F/features/notas/agrupar.ts` · Baja
Orden de las notas. [F/features/notas/agrupar.ts:1-2]  
*Criticidad:* Presentación.  
*Sale a:* F/api/types.ts (L3)  
*Entra desde:* F/features/notas/NotasPage.tsx:13

#### `F/features/nutricion/CalendarioDietas.tsx` · Baja
Calendario de menús. [F/features/nutricion/CalendarioDietas.tsx:1]  
*Criticidad:* Lectura.  
*Sale a:* F/api/types.ts (L3), F/components/common/MetricCard.tsx (L4), F/components/common/States.tsx (L5), F/components/common/Steps.tsx (L6), F/components/ui/button.tsx (L7), F/utils/cn.ts (L8), F/utils/dates.ts (L9) · *librerías:* react (L2)  
*Entra desde:* F/features/nutricion/NutricionPage.tsx:11

#### `F/features/nutricion/MealCalendar.tsx` · Media
Apuntar comidas. [F/features/nutricion/MealCalendar.tsx:1]  
*Criticidad:* Escribe datos.  
*Sale a:* F/api/mutations.ts (L3), F/api/queryKeys.ts (L4), F/api/types.ts (L5), F/components/common/ConfirmDialog.tsx (L6), F/components/common/Field.tsx (L7), F/components/common/States.tsx (L8), F/components/ui/button.tsx (L9), F/data/context.ts (L10), F/features/nutricion/MealForm.tsx (L14), F/features/nutricion/comidas.ts (L13), F/utils/dates.ts (L11), F/utils/format.ts (L12) · *librerías:* react (L2)  
*Entra desde:* F/features/nutricion/NutricionPage.tsx:12

#### `F/features/nutricion/MealForm.tsx` · Media
Formulario de comida. [F/features/nutricion/MealForm.tsx:6]  
*Criticidad:* Escribe datos.  
*Sale a:* F/components/common/Field.tsx (L2), F/components/ui/button.tsx (L3), F/features/nutricion/comidas.ts (L4) · *librerías:* react (L1)  
*Entra desde:* F/features/nutricion/MealCalendar.tsx:14

#### `F/features/nutricion/NutricionPage.tsx` · Media
Pestaña Nutrición. [F/features/nutricion/NutricionPage.tsx:1]  
*Criticidad:* Orientación de comida.  
*Sale a:* F/api/types.ts (L2), F/components/charts/TimeSeriesChart.tsx (L3), F/components/common/Card.tsx (L4), F/components/common/MetricCard.tsx (L5), F/components/common/QueryView.tsx (L6), F/components/common/States.tsx (L7), F/components/common/Table.tsx (L8), F/features/nutricion/CalendarioDietas.tsx (L11), F/features/nutricion/MealCalendar.tsx (L12), F/utils/dates.ts (L9), F/utils/format.ts (L10)  
*Entra desde:* F/app/router.tsx:10

#### `F/features/nutricion/comidas.ts` · Baja
Momentos del día. [F/features/nutricion/comidas.ts:1]  
*Criticidad:* Catálogo.  
*Sale a:* F/api/types.ts (L2)  
*Entra desde:* F/features/nutricion/MealCalendar.tsx:13, F/features/nutricion/MealForm.tsx:4

#### `F/features/peso/PesoPage.tsx` · Media
Pestaña Peso. [F/features/peso/PesoPage.tsx:1]  
*Criticidad:* Seguimiento de la meta.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/QueryView.tsx (L4), F/components/common/States.tsx (L5), F/components/common/Table.tsx (L6), F/features/peso/WeightCharts.tsx (L8), F/utils/format.ts (L7)  
*Entra desde:* F/app/router.tsx:11

#### `F/features/peso/WeightCharts.tsx` · Baja
Gráficas de peso. [F/features/peso/WeightCharts.tsx:47]  
*Criticidad:* Presentación.  
*Sale a:* F/api/types.ts (L1), F/components/charts/TimeSeriesChart.tsx (L2), F/components/common/Card.tsx (L3), F/components/common/States.tsx (L4), F/utils/dates.ts (L5), F/utils/format.ts (L6)  
*Entra desde:* F/features/peso/PesoPage.tsx:8

#### `F/features/plan/Calendario.tsx` · Media
Calendario mensual del plan. [F/features/plan/Calendario.tsx:18]  
*Criticidad:* Consulta.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/ui/button.tsx (L4), F/features/fichas/useFicha.ts (L5), F/features/plan/dia.ts (L6), F/utils/cn.ts (L9), F/utils/dates.ts (L7), F/utils/format.ts (L8) · *librerías:* react (L1)  
*Entra desde:* F/features/plan/PlanPage.tsx:8

#### `F/features/plan/Cumplimiento.tsx` · Media
Previsto frente a hecho. [F/features/plan/Cumplimiento.tsx:43]  
*Criticidad:* Consulta.  
*Sale a:* F/api/types.ts (L1), F/components/common/Card.tsx (L2), F/components/common/States.tsx (L4), F/components/common/Table.tsx (L3), F/utils/format.ts (L5)  
*Entra desde:* F/features/plan/PlanPage.tsx:9

#### `F/features/plan/PlanPage.tsx` · Alta
Pestaña Plan. [F/features/plan/PlanPage.tsx:1]  
*Criticidad:* Centro de la preparación.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/MetricCard.tsx (L4), F/components/common/QueryView.tsx (L5), F/features/plan/Calendario.tsx (L8), F/features/plan/Cumplimiento.tsx (L9), F/features/plan/SincronizarPlan.tsx (L10), F/utils/dates.ts (L6), F/utils/format.ts (L7)  
*Entra desde:* F/app/router.tsx:12

#### `F/features/plan/SincronizarPlan.tsx` · Alta
Botón «Sincronizar» del plan. [F/features/plan/SincronizarPlan.tsx:1]  
*Criticidad:* Cambia el plan guardado.  
*Sale a:* F/api/client.ts (L3), F/api/errors.ts (L4), F/api/queryKeys.ts (L5), F/components/ui/button.tsx (L6) · *librerías:* @tanstack/react-query (L2)  
*Entra desde:* F/features/plan/PlanPage.tsx:10

#### `F/features/plan/dia.ts` · Baja
Textos de las sesiones de un día. [F/features/plan/dia.ts:1]  
*Criticidad:* Formato.  
*Sale a:* F/api/types.ts (L2)  
*Entra desde:* F/features/agenda/AgendaPage.tsx:8, F/features/fichas/FichaSesion.tsx:8, F/features/hoy/HoyPage.tsx:12, F/features/plan/Calendario.tsx:6

#### `F/features/resumen/ResumenPage.tsx` · Media
Pestaña Resumen. [F/features/resumen/ResumenPage.tsx:105]  
*Criticidad:* Visión general.  
*Sale a:* F/api/types.ts (L1), F/components/charts/CategoryChart.tsx (L2), F/components/common/Card.tsx (L3), F/components/common/MetricCard.tsx (L4), F/components/common/QueryView.tsx (L5), F/components/common/States.tsx (L6), F/utils/dates.ts (L7), F/utils/format.ts (L8)  
*Entra desde:* F/app/router.tsx:13

#### `F/features/seguimiento/Datos.tsx` · Media
Exportar e importar el registro en CSV. [F/features/seguimiento/Datos.tsx:10]  
*Criticidad:* Puede sobrescribir registros.  
*Sale a:* F/api/queryKeys.ts (L3), F/api/types.ts (L4), F/components/common/Card.tsx (L5), F/components/ui/button.tsx (L6), F/data/context.ts (L7), F/features/seguimiento/reglas.ts (L8) · *librerías:* @tanstack/react-query (L1), react (L2)  
*Entra desde:* F/features/seguimiento/SeguimientoPage.tsx:10

#### `F/features/seguimiento/RegistroDia.tsx` · Media
Apuntar el día, rellenado con Garmin. [F/features/seguimiento/RegistroDia.tsx:11]  
*Criticidad:* Datos de salud.  
*Sale a:* F/api/types.ts (L2), F/components/common/Card.tsx (L3), F/components/common/Field.tsx (L4), F/components/ui/button.tsx (L5), F/features/seguimiento/reglas.ts (L6) · *librerías:* react (L1)  
*Entra desde:* F/features/seguimiento/SeguimientoPage.tsx:11

#### `F/features/seguimiento/SeguimientoPage.tsx` · Media
Pestaña Seguimiento. [F/features/seguimiento/SeguimientoPage.tsx:23]  
*Criticidad:* Registro diario.  
*Sale a:* F/api/queryKeys.ts (L3), F/api/types.ts (L4), F/components/common/Card.tsx (L5), F/components/common/QueryView.tsx (L6), F/components/common/States.tsx (L7), F/data/context.ts (L8), F/features/seguimiento/Datos.tsx (L10), F/features/seguimiento/RegistroDia.tsx (L11), F/features/seguimiento/Semanas.tsx (L12), F/features/seguimiento/Simulador.tsx (L13), F/utils/dates.ts (L9) · *librerías:* @tanstack/react-query (L1), react (L2)  
*Entra desde:* F/app/router.tsx:14

#### `F/features/seguimiento/Semanas.tsx` · Baja
Plan frente a realidad por semana. [F/features/seguimiento/Semanas.tsx:11]  
*Criticidad:* Informativo.  
*Sale a:* F/api/types.ts (L1), F/components/common/Card.tsx (L2), F/components/common/Table.tsx (L3), F/utils/format.ts (L4)  
*Entra desde:* F/features/seguimiento/SeguimientoPage.tsx:12

#### `F/features/seguimiento/Simulador.tsx` · Baja
Ritmos de carrera para un tiempo. [F/features/seguimiento/Simulador.tsx:10]  
*Criticidad:* Calculadora.  
*Sale a:* F/components/common/Card.tsx (L2), F/components/common/Field.tsx (L3), F/components/common/Table.tsx (L4), F/features/seguimiento/reglas.ts (L5) · *librerías:* react (L1)  
*Entra desde:* F/features/seguimiento/SeguimientoPage.tsx:13

#### `F/features/seguimiento/reglas.ts` · Media
Semáforo, ritmos y CSV. [F/features/seguimiento/reglas.ts:1]  
*Criticidad:* Orientación de salud.  
*Sale a:* F/api/types.ts (L2)  
*Entra desde:* F/features/seguimiento/Datos.tsx:8, F/features/seguimiento/RegistroDia.tsx:6, F/features/seguimiento/Simulador.tsx:5

### 4.12 Web: construcción y servidor

#### `frontend/eslint.config.js` · Baja
Reglas de estilo. [frontend/eslint.config.js:1-15]  
*Criticidad:* Solo calidad.  
*Sale a:* nada propio · *librerías:* @eslint/js (L1), eslint-plugin-react-hooks (L2), globals (L3), typescript-eslint (L4)  
*Entra desde:* ningún import de producto

#### `frontend/index.html` · Media
Página que carga la web. [frontend/index.html:1-15]  
*Criticidad:* Entrada.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `frontend/montaje.py` · Alta
Compila la web si ha cambiado. [frontend/montaje.py:1-8]  
*Criticidad:* Sin él no se actualiza lo que se ve.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto · *pruebas:* 3 (p. ej. backend/tests/performance/auditoria/compilacion.py:13)

#### `frontend/playwright.config.ts` · Baja
Configuración de pruebas de navegador. [frontend/playwright.config.ts:3]  
*Criticidad:* Solo pruebas.  
*Sale a:* nada propio · *librerías:* @playwright/test (L1)  
*Entra desde:* ningún import de producto

#### `frontend/serve.py` · Alta
Sirve la web solo en este ordenador. [frontend/serve.py:1-5]  
*Criticidad:* Sin él no hay página.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto · *pruebas:* 2 (p. ej. backend/tests/performance/auditoria/hijo.py:24)

#### `frontend/vite.config.ts` · Media
Compilación y puertos. [frontend/vite.config.ts:8]  
*Criticidad:* Construcción.  
*Sale a:* nada propio · *librerías:* @tailwindcss/vite (L2), @vitejs/plugin-react (L3), node:path (L1), vite (L4)  
*Entra desde:* frontend/vitest.config.ts:2

#### `frontend/vitest.config.ts` · Baja
Configuración de pruebas. [frontend/vitest.config.ts:12]  
*Criticidad:* Solo pruebas.  
*Sale a:* frontend/vite.config.ts (L2) · *librerías:* vitest (L1)  
*Entra desde:* ningún import de producto

### 4.13 Herramientas, CI, Git y lanzadores

#### `.claude/hooks/rama-del-cambio.sh` · Media
Impide que el agente edite fuera de rama. [.claude/hooks/rama-del-cambio.sh:2-5]  
*Criticidad:* Disciplina de Git.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `.githooks/commit-msg` · Media
Exige el formato del mensaje. [.githooks/commit-msg:2]  
*Criticidad:* Disciplina de Git.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `.githooks/comun.sh` · Media
Expresiones compartidas de la política. [.githooks/comun.sh:1-2]  
*Criticidad:* Lo usan los hooks.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `.githooks/pre-commit` · Media
Impide commits fuera de una rama de cambio. [.githooks/pre-commit:2]  
*Criticidad:* Disciplina de Git.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `.githooks/pre-push` · Alta
Impide subir directamente a main. [.githooks/pre-push:2]  
*Criticidad:* Protege main.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `.github/workflows/ci.yml` · Alta
Comprobaciones automáticas en cada PR. [.github/workflows/ci.yml:1-3]  
*Criticidad:* Barrera antes de main.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `Abrir dashboard.bat` · Alta
Doble clic para abrir el panel. [Abrir dashboard.bat:2]  
*Criticidad:* Forma habitual de usarlo.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `Actualizar dashboard.bat` · Media
Doble clic para sincronizar Garmin. [Actualizar dashboard.bat:2-5]  
*Criticidad:* Hay botón equivalente.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `comprobar.py` · Alta
Puerta de calidad: specs, plan, coherencia, privacidad, Git y CI. [comprobar.py:1-19]  
*Criticidad:* La CI entera pasa por él.  
*Sale a:* B/domain/calculations/coherencia.py (L192), B/domain/errors.py (L194), B/domain/plan_formato.py (L1239), B/domain/plan_validacion.py (L246), B/main.py (L895), B/repositories/plan_codigo.py (L247), B/repositories/training_plan.py (L195)  
*Entra desde:* ningún import de producto · *pruebas:* 7 (p. ej. backend/tests/contract/test_api_entrenamientos_pdf.py:7)

#### `docs/generar.py` · Baja
Genera el documento de ingeniería inversa. [docs/generar.py:1-14]  
*Criticidad:* Documentación.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `run_sync.bat` · Baja
Sincronizar sin ventana. [run_sync.bat:2-5]  
*Criticidad:* No está programado.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

### 4.14 Scripts que escriben en Garmin

#### `scripts/entrenamientos/arnes.py` · Media
Prueba los scripts contra un Garmin falso. [scripts/entrenamientos/arnes.py:1-10]  
*Criticidad:* Seguridad de escritura.  
*Sale a:* nada propio · *librerías:* garminconnect (L32)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_club_5x1000_progresivo.py` · Baja
Sustituye una sesión concreta del club. [scripts/entrenamientos/create_club_5x1000_progresivo.py:1]  
*Criticidad:* Script de una sola vez.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L2) · *librerías:* garminconnect (L3)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_club_5x1000_progresivo_suave.py` · Baja
Versión suave de la anterior. [scripts/entrenamientos/create_club_5x1000_progresivo_suave.py:1]  
*Criticidad:* Script de una sola vez.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L2) · *librerías:* garminconnect (L3)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_club_november.py` · Baja
Sesiones del club de noviembre; borra las antiguas. [scripts/entrenamientos/create_club_november.py:1-2]  
*Criticidad:* Fechas ya pasadas; escribe si se ejecuta.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L3) · *librerías:* garminconnect (L4)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_pista_9_12_suave.py` · Baja
Versión suave de una pista. [scripts/entrenamientos/create_pista_9_12_suave.py:1-4]  
*Criticidad:* Fecha ya pasada.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L5) · *librerías:* garminconnect (L6)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_pista_diciembre.py` · Baja
Cinco sesiones de pista de diciembre. [scripts/entrenamientos/create_pista_diciembre.py:1-4]  
*Criticidad:* Puntual; escribe si se ejecuta.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L5) · *librerías:* garminconnect (L6)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_workout_10x400.py` · Baja
Crea un 10×400. [scripts/entrenamientos/create_workout_10x400.py:1]  
*Criticidad:* Ejemplo puntual.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L2) · *librerías:* garminconnect (L3)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_workout_300_800.py` · Baja
Crea un 300+800. [scripts/entrenamientos/create_workout_300_800.py:1]  
*Criticidad:* Ejemplo puntual.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L2) · *librerías:* garminconnect (L3)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/create_zara_race.py` · Baja
Ritmos km a km de una carrera de 2026. [scripts/entrenamientos/create_zara_race.py:1-3]  
*Criticidad:* Carrera ya pasada.  
*Sale a:* scripts/entrenamientos/garmin_comun.py (L4) · *librerías:* garminconnect (L5)  
*Entra desde:* ningún import de producto

#### `scripts/entrenamientos/garmin_comun.py` · Alta
Protección y subida común de los scripts. [scripts/entrenamientos/garmin_comun.py:1-10]  
*Criticidad:* Impide escribir sin --ejecutar.  
*Sale a:* nada propio · *librerías:* garminconnect (L29)  
*Entra desde:* scripts/entrenamientos/create_club_5x1000_progresivo.py:2, scripts/entrenamientos/create_club_5x1000_progresivo_suave.py:2, scripts/entrenamientos/create_club_november.py:3, scripts/entrenamientos/create_pista_9_12_suave.py:5, scripts/entrenamientos/create_pista_diciembre.py:5, scripts/entrenamientos/create_workout_10x400.py:2, scripts/entrenamientos/create_workout_300_800.py:2, scripts/entrenamientos/create_zara_race.py:4

#### `scripts/material/assign_novablast.py` · Baja
Asigna unas zapatillas a las carreras. [scripts/material/assign_novablast.py:1-2]  
*Criticidad:* Puntual; escribe si se ejecuta.  
*Sale a:* nada propio · *librerías:* garminconnect (L13)  
*Entra desde:* ningún import de producto

### 4.15 Referencia JavaScript (`ui/`)

#### `ui/actividad.js` · Baja
Referencia antigua de Actividad. [ui/actividad.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/agenda.js` · Baja
Referencia antigua de Agenda. [ui/agenda.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/articulos.js` · Baja
Referencia antigua de Artículos. [ui/articulos.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/comparar.js` · Baja
Referencia antigua de comparar. [ui/comparar.js:1]  
*Criticidad:* Solo pruebas.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/comparar_pruebas.js` · Baja
Pruebas de la referencia. [ui/comparar_pruebas.js:1-2]  
*Criticidad:* Solo pruebas.  
*Sale a:* nada propio · *librerías:* fs (L3), path (L3), vm (L3)  
*Entra desde:* ningún import de producto

#### `ui/forma.js` · Baja
Referencia antigua de Forma. [ui/forma.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/formato.js` · Baja
Referencia antigua de formatos. [ui/formato.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/nutricion.js` · Baja
Referencia antigua de Nutrición. [ui/nutricion.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/peso.js` · Baja
Referencia antigua de Peso. [ui/peso.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/plan.js` · Media
Lógica antigua del plan: referencia de pruebas y fuente de tipos de día. [ui/plan.js:1]  
*Criticidad:* La validación del plan lo lee.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/resumen.js` · Baja
Referencia antigua de Resumen. [ui/resumen.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/salud.js` · Baja
Referencia antigua de salud. [ui/salud.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

#### `ui/tipos.js` · Baja
Referencia antigua de tipos. [ui/tipos.js:1]  
*Criticidad:* Solo pruebas de equivalencia.  
*Sale a:* nada propio  
*Entra desde:* ningún import de producto

## 5. Pruebas

| Carpeta | Ficheros | Ejemplo | Criticidad |
|---|---|---|---|
| `backend/tests` | 1 | [backend/tests/__init__.py:1] | Media |
| `backend/tests/contract` | 8 | [backend/tests/contract/test_api_entrenamientos_pdf.py:1] | Alta |
| `backend/tests/fixtures` | 9 | [backend/tests/fixtures/plan_garmin.py:1] | Media |
| `backend/tests/golden` | 30 | [backend/tests/golden/capturar_actividad.js:1] | Media |
| `backend/tests/integration` | 11 | [backend/tests/integration/entradas_sinteticas.py:1] | Alta |
| `backend/tests/performance` | 31 | [backend/tests/performance/auditoria/__init__.py:1] | Media |
| `backend/tests/unit` | 49 | [backend/tests/unit/dobles_pdf.py:1] | Alta |
| `frontend/src/test` | 2 | [frontend/src/test/render.tsx:1] | Media |
| `frontend/tests` | 8 | [frontend/tests/test_arquitectura.py:1] | Media |
| `frontend/tests/e2e` | 15 | [frontend/tests/e2e/accesibilidad-manual.spec.ts:1] | Media |
| `frontend/tests/fixtures` | 24 | [frontend/tests/fixtures/generar.py:1] | Media |
| `frontend/tests/integration` | 8 | [frontend/tests/integration/api/errores.test.ts:1] | Media |
| `frontend/tests/lib` | 2 | [frontend/tests/lib/navegador.cjs:1] | Media |
| `frontend/tests/performance` | 5 | [frontend/tests/performance/auditoria.cjs:1] | Media |
| `frontend/tests/unit` | 7 | [frontend/tests/unit/components/charts/graficas.test.tsx:1] | Media |
| `frontend/tests/visual` | 123 | [frontend/tests/visual/capturar.cjs:1] | Media |

La CI las ejecuta desde `comprobar.py ci` [.github/workflows/ci.yml:1] y con npm [.github/workflows/ci.yml:83].

## 6. Specs y gobierno

Proceso: [.claude/rules/sdd.md:1]; reparto entre agentes [AGENTS.md:1]; documentación: [ARQUITECTURA.md:1], [CHANGELOG.md:1], [docs/criterios.md:1]. Herramientas de Spec Kit en `.specify/` [.specify/memory/constitution.md:2] y skills para Codex en `.agents/skills/` [.specify/memory/constitution.md:15]. Criticidad media: gobiernan cómo se cambia el producto, no cómo funciona.

| Spec | Estado | Evidencia |
|---|---|---|
| 0001-reglas-del-proyecto | cerrada | [specs/0001-reglas-del-proyecto/spec.md:3] |
| 0002-scripts-entrenamientos-referencia | cerrada | [specs/0002-scripts-entrenamientos-referencia/spec.md:3] |
| 0003-backlog-al-cierre | sustituida por 0004 | [specs/0003-backlog-al-cierre/spec.md:3] |
| 0004-backlog-por-spec-con-estado | cerrada | [specs/0004-backlog-por-spec-con-estado/spec.md:3] |
| 0005-comprobacion-automatica | cerrada | [specs/0005-comprobacion-automatica/spec.md:3] |
| 0006-plan-en-json | cerrada | [specs/0006-plan-en-json/spec.md:3] |
| 0007-objetos-con-nombre | cerrada | [specs/0007-objetos-con-nombre/spec.md:3] |
| 0008-diseno-hoy-agenda-colores | cerrada | [specs/0008-diseno-hoy-agenda-colores/spec.md:3] |
| 0009-decimales-con-coma | cerrada | [specs/0009-decimales-con-coma/spec.md:3] |
| 0010-validar-plan-json | cerrada | [specs/0010-validar-plan-json/spec.md:3] |
| 0011-reglas-sin-venv | cerrada | [specs/0011-reglas-sin-venv/spec.md:3] |
| 0012-modulo-comun-entrenamientos | cerrada | [specs/0012-modulo-comun-entrenamientos/spec.md:3] |
| 0013-textos-de-sesion-a-datos | cerrada | [specs/0013-textos-de-sesion-a-datos/spec.md:3] |
| 0014-semanas-y-carreras-con-nombre | cerrada | [specs/0014-semanas-y-carreras-con-nombre/spec.md:3] |
| 0015-forma-y-peso-con-nombre | cerrada | [specs/0015-forma-y-peso-con-nombre/spec.md:3] |
| 0016-comprobacion-en-navegador | cerrada | [specs/0016-comprobacion-en-navegador/spec.md:3] |
| 0017-eje-grafica-sueno | cerrada | [specs/0017-eje-grafica-sueno/spec.md:3] |
| 0018-tarjetas-plan-a-datos | cerrada | [specs/0018-tarjetas-plan-a-datos/spec.md:3] |
| 0019-plantillas-textos-con-datos | cerrada | [specs/0019-plantillas-textos-con-datos/spec.md:3] |
| 0020-mas-comprobaciones | cerrada | [specs/0020-mas-comprobaciones/spec.md:3] |
| 0021-organizacion-material-y-reglas | cerrada | [specs/0021-organizacion-material-y-reglas/spec.md:3] |
| 0022-documentacion-html | cerrada | [specs/0022-documentacion-html/spec.md:3] |
| 0023-comprobar-docs | cerrada | [specs/0023-comprobar-docs/spec.md:3] |
| 0024-auditoria-criterios | cerrada | [specs/0024-auditoria-criterios/spec.md:3] |
| 0025-sincronizar-hasta-hoy | cerrada | [specs/0025-sincronizar-hasta-hoy/spec.md:3] |
| 0026-menu-superior-fijo | cerrada | [specs/0026-menu-superior-fijo/spec.md:3] |
| 0027-menu-iconos-arriba | cerrada | [specs/0027-menu-iconos-arriba/spec.md:3] |
| 0028-navbar-desplegable | cerrada | [specs/0028-navbar-desplegable/spec.md:3] |
| 0029-actividad-agenda-menu | cerrada | [specs/0029-actividad-agenda-menu/spec.md:3] |
| 0030-hoy-resumen-acabados | cerrada | [specs/0030-hoy-resumen-acabados/spec.md:3] |
| 0031-postgresql-docker | cerrada | [specs/0031-postgresql-docker/spec.md:3] |
| 0032-apk-cordova | sustituida | [specs/0032-apk-cordova/spec.md:3] |
| 0033-app-nativa-kotlin | sustituida | [specs/0033-app-nativa-kotlin/spec.md:3] |
| 0034-app-nativa-paridad | sustituida | [specs/0034-app-nativa-paridad/spec.md:3] |
| 0035-menu-inferior-nativa | sustituida | [specs/0035-menu-inferior-nativa/spec.md:3] |
| 0036-historico-git | cerrada | [specs/0036-historico-git/spec.md:3] |
| 0037-base-datos-supabase | descartada | [specs/0037-base-datos-supabase/spec.md:3] |
| 0040-plan-en-supabase | cerrada | [specs/0040-plan-en-supabase/spec.md:3] |
| 0041-todo-en-supabase | cerrada | [specs/0041-todo-en-supabase/spec.md:3] |
| 0042-notas-supabase | cerrada | [specs/0042-notas-supabase/spec.md:3] |
| 0043-hoy-sesion-siguiente | cerrada | [specs/0043-hoy-sesion-siguiente/spec.md:3] |
| 0044-guia-de-arranque | cerrada | [specs/0044-guia-de-arranque/spec.md:3] |
| 0045-km-semanales-unificados | cerrada | [specs/0045-km-semanales-unificados/spec.md:3] |
| 0046-skill-unica | cerrada | [specs/0046-skill-unica/spec.md:3] |
| 0047-reparto-km-por-dias | cerrada | [specs/0047-reparto-km-por-dias/spec.md:3] |
| 0048-plan-rehecho | cerrada | [specs/0048-plan-rehecho/spec.md:3] |
| 0049-dashboard-en-vivo | cerrada | [specs/0049-dashboard-en-vivo/spec.md:3] |
| 0050-openapi | cerrada | [specs/0050-openapi/spec.md:3] |
| 0051-sync-cambios-y-huecos | cerrada | [specs/0051-sync-cambios-y-huecos/spec.md:3] |
| 0052-hoy-al-dia | cerrada | [specs/0052-hoy-al-dia/spec.md:3] |
| 0053-dieta-en-hoy | cerrada | [specs/0053-dieta-en-hoy/spec.md:3] |
| 0054-calendario-nutricion | cerrada | [specs/0054-calendario-nutricion/spec.md:3] |
| 0055-zapatillas-estado-tecnica | cerrada | [specs/0055-zapatillas-estado-tecnica/spec.md:3] |
| 0056-plan-sin-contradicciones | cerrada | [specs/0056-plan-sin-contradicciones/spec.md:3] |
| 0057-usuario-y-roles | cerrada | [specs/0057-usuario-y-roles/spec.md:3] |
| 0058-sincronizar-desde-el-dashboard | cerrada | [specs/0058-sincronizar-desde-el-dashboard/spec.md:3] |
| 0059-app-del-reloj-connectiq | descartada | [specs/0059-app-del-reloj-connectiq/spec.md:3] |
| 0060-composicion-corporal-bascula | cerrada | [specs/0060-composicion-corporal-bascula/spec.md:3] |
| 0061-regla-del-peso | cerrada | [specs/0061-regla-del-peso/spec.md:3] |
| 0062-dias-de-club-en-lila | cerrada | [specs/0062-dias-de-club-en-lila/spec.md:3] |
| 0063-coherencia-de-pestanas | cerrada | [specs/0063-coherencia-de-pestanas/spec.md:3] |
| 0064-agenda-de-comidas | cerrada | [specs/0064-agenda-de-comidas/spec.md:3] |
| 0065-pestana-articulos | cerrada | [specs/0065-pestana-articulos/spec.md:3] |
| 0066-regla-revision-media | cerrada | [specs/0066-regla-revision-media/spec.md:3] |
| 0067-media-manana-en-menus | cerrada | [specs/0067-media-manana-en-menus/spec.md:3] |
| 0068-vo2-y-predicciones-diarias | cerrada | [specs/0068-vo2-y-predicciones-diarias/spec.md:3] |
| 0069-repasar-actividades-7-dias | cerrada | [specs/0069-repasar-actividades-7-dias/spec.md:3] |
| 0070-contradicciones-pestanas | cerrada | [specs/0070-contradicciones-pestanas/spec.md:3] |
| 0071-reglas-revision-y-pasar | cerrada | [specs/0071-reglas-revision-y-pasar/spec.md:3] |
| 0072-colores-fases-plan | cerrada | [specs/0072-colores-fases-plan/spec.md:3] |
| 0073-script-dashboard-al-dia | cerrada | [specs/0073-script-dashboard-al-dia/spec.md:3] |
| 0074-jueves-dieta-suave | cerrada | [specs/0074-jueves-dieta-suave/spec.md:3] |
| 0075-conexion-cortada-sin-traza | cerrada | [specs/0075-conexion-cortada-sin-traza/spec.md:3] |
| 0076-incorporar-spec-kit | cerrada | [specs/0076-incorporar-spec-kit/spec.md:3] |
| 0077-reglas-sin-worktrees | cerrada | [specs/0077-reglas-sin-worktrees/spec.md:7] |
| 0078-politica-git | cerrada | [specs/0078-politica-git/spec.md:7] |
| 0079-claude-md-corto | cerrada | [specs/0079-claude-md-corto/spec.md:7] |
| 0080-git-obligatorio | cerrada | [specs/0080-git-obligatorio/spec.md:7] |
| 0081-comparar-entrenamientos | cerrada | [specs/0081-comparar-entrenamientos/spec.md:7] |
| 0082-gobernanza-multiagente | cerrada | [specs/0082-gobernanza-multiagente/spec.md:7] |
| 0084-flujo-handoff | cerrada | [specs/0084-flujo-handoff/spec.md:7] |
| 0085-ci-calidad-automatica | cerrada | [specs/0085-ci-calidad-automatica/spec.md:7] |
| 0086-auditoria-independiente | descartada | [specs/0086-auditoria-independiente/spec.md:7] |
| 0087-base-datos-local | sustituida por 0088 | [specs/0087-base-datos-local/spec.md:7] |
| 0088-base-datos-local | cerrada | [specs/0088-base-datos-local/spec.md:7] |
| 0089-separacion-backend-frontend | cerrada | [specs/0089-separacion-backend-frontend/spec.md:7] |
| 0090-pestanas-sin-recalcular | cerrada | [specs/0090-pestanas-sin-recalcular/spec.md:7] |
| 0091-backend-api-local | cerrada | [specs/0091-backend-api-local/spec.md:7] |
| 0093-modernizacion-frontend | cerrada | [specs/0093-modernizacion-frontend/spec.md:7] |
| 0094-diseno-premium | cerrada | [specs/0094-diseno-premium/spec.md:7] |
| 0095-eliminar-aplicaciones-antiguas | cerrada | [specs/0095-eliminar-aplicaciones-antiguas/spec.md:7] |
| 0096-auditoria-rendimiento | cerrada | [specs/0096-auditoria-rendimiento/spec.md:7] |
| 0098-importar-pdf-entrenamientos | cerrada | [specs/0098-importar-pdf-entrenamientos/spec.md:7] |
| 0099-plan-multisesion | cerrada | [specs/0099-plan-multisesion/spec.md:7] |
| 0100-sincronizacion-plan-garmin | aprobada | [specs/0100-sincronizacion-plan-garmin/spec.md:7] |
| 0101-imc-bascula | en curso | [specs/0101-imc-bascula/spec.md:7] |

## 7. Zonas oscuras

### 7.1 Funcionalidades incompletas o con riesgo

1. **Recálculo: un fallo de Garmin no se puede reintentar.** El plan se guarda antes de subir nada [B/services/recalculo_service.py:38]; si una subida falla solo se cuenta [B/services/recalculo_service.py:52]. Como la propuesta se calcula desde el plan ya cambiado [B/services/recalculo_service.py:11], pulsar de nuevo no vuelve a ofrecer ese día y el reloj se queda con la sesión anterior.
2. **Sin pruebas propias** de Recalcular ni de Seguimiento: en las pruebas de la web solo hay sustitutos [F/test/render.tsx:44] [F/test/render.tsx:48]; no hay fichero de prueba en `backend/tests/` que los nombre.
3. **Specs 0102 y 0103 citadas pero inexistentes** [B/repositories/seguimiento.py:1] [B/domain/calculations/recalculo.py:1]: no hay carpeta en `specs/` (la tabla del apartado 6 acaba en 0101) y `CHANGELOG.md`, `ARQUITECTURA.md` y `docs/criterios.md` no mencionan ninguna de las dos funciones, contra el principio VII [.specify/memory/constitution.md:73].
4. **SQL fuera de `repositories/`** en el recálculo [B/services/recalculo_service.py:61], contra la restricción técnica [.specify/memory/constitution.md:105].
5. **Fechas y ritmos escritos en el código**: recálculo [B/domain/calculations/recalculo.py:11] [B/domain/calculations/recalculo.py:12], Seguimiento [F/features/seguimiento/Semanas.tsx:7] y simulador [F/features/seguimiento/Simulador.tsx:11], contra el principio I [.specify/memory/constitution.md:35] y la regla de coherencia [.claude/rules/coherencia.md:7].
6. **Semáforo calculado dos veces**, en la web [F/features/seguimiento/reglas.ts:6] y en el backend [B/domain/calculations/recalculo.py:19]; el principio VI pide que la web solo pinte [.specify/memory/constitution.md:67]. Si se cambia uno, divergen.
7. **Specs sin cerrar** aunque su código está en `main`: 0100 (aprobada) [specs/0100-sincronizacion-plan-garmin/spec.md:7] y 0101 (en curso) [specs/0101-imc-bascula/spec.md:7].
8. **Excepción caducada que sigue escrita**: la 0096 está cerrada [specs/0096-auditoria-rendimiento/spec.md:7] y la excepción caduca con su cierre [.specify/memory/constitution.md:111], pero sigue en [CLAUDE.md:3], [.claude/rules/git.md:3] y [.claude/rules/sdd.md:3].

### 7.2 Código muerto o sin uso en el producto

| Elemento | Evidencia | Observación |
|---|---|---|
| `B/domain/ports.py` · `RepositorioDatos` | [B/domain/ports.py:8] | Cinco interfaces que nadie importa. |
| `B/integrations/mcp_boundary.py` · `PuertoMCP` | [B/integrations/mcp_boundary.py:10] | Hueco para una integración que no existe. |
| `B/repositories/user_context.py` · `contexto_actual` | [B/repositories/user_context.py:6] | Nadie lo importa. |
| `B/domain/entities.py` · `PesoBascula` | [B/domain/entities.py:38] | Entidad sin referencias. |
| `B/domain/calculations/nutricion.py` · `_rango` | [B/domain/calculations/nutricion.py:25] | Función privada sin llamadas. |
| `F/components/common/KpiCard.tsx` · `colorTono` | [F/components/common/KpiCard.tsx:15] | Exportado y no usado. |
| `B/domain/calculations/actividad.py` · `buscar_actividades` | [B/domain/calculations/actividad.py:119] | Solo lo usan las pruebas. |
| `B/domain/calculations/comparar.py` · `marcar_comparar` | [B/domain/calculations/comparar.py:268] | Solo lo usan las pruebas. |
| `B/domain/calculations/comparar.py` · `aviso_comparar` | [B/domain/calculations/comparar.py:280] | Solo lo usan las pruebas. |
| `B/domain/calculations/plan_semana.py` · `tarjeta_hoy` | [B/domain/calculations/plan_semana.py:88] | Solo lo usan las pruebas. |
| `B/domain/calculations/plan_semana.py` · `km_plan_semana` | [B/domain/calculations/plan_semana.py:129] | Solo lo usan las pruebas. |
| `B/repositories/garmin_data.py` · `proyectar_datos` | [B/repositories/garmin_data.py:276] | Solo lo usan las pruebas. |
| `B/repositories/garmin_data.py` · `proyectar_detalle` | [B/repositories/garmin_data.py:300] | Solo lo usan las pruebas. |
| `B/repositories/garmin_data.py` · `leer_detalle_actividad` | [B/repositories/garmin_data.py:307] | Solo lo usan las pruebas. |
| `B/repositories/garmin_data.py` · `olvidar_actividades` | [B/repositories/garmin_data.py:335] | Solo lo usan las pruebas. |
| `B/services/vistas_service.py` · `para_pagina` | [B/services/vistas_service.py:31] | Solo lo usan las pruebas. |

La detección es por nombre en el código versionado: no descarta accesos dinámicos.

### 7.3 Rutas de la API que la web no llama

Báscula [B/api/v1/bascula.py:11], peso [B/api/v1/peso.py:10], plan [B/api/v1/plan.py:16], datos completos y salud [B/api/v1/dashboard.py:11]. La fuente de datos de la web no las incluye [F/data/connected.ts:8]. No son necesariamente código muerto: tienen pruebas de contrato y sirven a quien use la API local directamente.

### 7.4 Huérfanos y restos

- `ui/*.js` no se usa en ninguna interfaz [ui/plan.js:1], pero `ui/plan.js` sigue siendo necesario en producción [B/repositories/plan_codigo.py:3]: borrarlo rompería la validación del plan.
- Scripts de una sola vez para sesiones ya pasadas, sin ningún import: [scripts/entrenamientos/create_club_november.py:2], [scripts/entrenamientos/create_pista_9_12_suave.py:1], [scripts/entrenamientos/create_zara_race.py:1]. Se conservan como referencia; ejecutarlos con `--ejecutar` escribiría en Garmin.
- `run_sync.bat` no está programado y se conserva por si acaso [ARQUITECTURA.md:639].
- `backend/app/cli/backfill_stats.py` es una herramienta manual sin prueba ni llamada [B/cli/backfill_stats.py:1].

