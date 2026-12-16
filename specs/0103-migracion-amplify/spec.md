# 0103 Migración a Amplify

Estado en curso. El 15/12/2026 el propietario autorizó la migración propuesta y la implementación por Codex solo para 0103.

El propietario debe consultar y editar su panel sin depender del PC, con acceso autenticado y sin recursos de pago. Mantener React, PostgreSQL y el contrato de docs/openapi-v1.json. Python sigue operativo hasta verificar la sustitución.

- Una sesión anónima o de otra cuenta no puede leer ni cambiar datos, incluso mediante la API de datos directa.
- Las 35 operaciones de 24 rutas deben conservar resultados, errores y efectos para los mismos datos sintéticos. Registrar aparte cualquier excepción aprobada.
- La sincronización debe recuperar la sesión sin intervención habitual, evitar duplicados y avisar si requiere autenticar de nuevo. Ninguna prueba escribe en Garmin real.
- La interpretación de PDF con Ollama permanece inicialmente en local. No retirar la versión local ni declarar paridad completa mientras falte esa función.
- Verificar plan Basic, tamaño con índices y margen de crecimiento antes de migrar datos. Si falta capacidad, detener la publicación y comunicar el límite.

## Decisiones del propietario

| Fecha | ID | Decisión |
|---|---|---|
| 15/12/2026 | D1 | Opción A de [research.md](research.md): la sincronización con Garmin y las escrituras en Garmin siguen en el PC (Python) y escriben en la base de Amplify; la nube sirve el panel y los apuntes. Sincronizar, plan en Garmin y PDF responden en la nube «Solo desde el PC» (excepción E4 de [excepciones.md](excepciones.md)). |

| 15/12/2026 | D2 | **Aprobada** («Apruebo D2»): el Python de `backend/` en AWS Lambda, invocado solo por Amplify tras comprobar la sesión, en lugar de portarlo a Node (US2). Detalle y requisitos L1–L10 en [diseno-lambda.md](diseno-lambda.md). |
| 16/12/2026 | D5 | **Confirmada** por el propietario («Apruebo el cambio», «aplica los cambios» y «Sí, confirmo»). Cambia D1 en sincronizar: en producción, la Lambda (D2) ejecuta la misma sincronización que el PC cuando la cuenta propietaria pulsa el botón, sin argumentos de la petición y nunca `--borrar-eliminadas`. Inicia sesión en Garmin con usuario y contraseña de variables de entorno de producción que pone el propietario; ningún agente las escribe, lee ni muestra, y los tokens obtenidos no se guardan en ficheros ni registros. Dónde se leen (variables de la Lambda, recomendado, o variable secreta de Amplify que el servidor pasa a la Lambda) lo elige el propietario al aprobar el plan. Escribir en Garmin, el plan en Garmin y el PDF siguen solo en el PC (E4). Riesgos para el plan: MFA, captcha o bloqueo de cuenta o IP por Garmin (prueba controlada, aviso sin datos, sin reintentos en bucle), límite de 15 min de Lambda, pausas entre llamadas y dos orígenes de sincronización sin pisarse. Ninguna prueba toca Garmin real. |
| 16/12/2026 | D6 | **Aprobada** por el propietario («quiero el cambio», tras añadir `OPENAI_API_KEY` como secreto de Amplify). En producción, interpretar un PDF usa la API de OpenAI con respuesta obligada al mismo esquema JSON que Ollama; en el PC sigue Ollama. Solo va el texto de cada casilla; la clave pasa del servidor de Amplify a la Lambda solo en `POST /entrenamientos-pdf/interpretar`, como las credenciales de D5. PDF de 4 MB como máximo en la nube (límite de Lambda). Publicar y programar en Garmin siguen solo en el PC (E4). |
| 16/12/2026 | D7 | **Aprobada** por el propietario («Sí, habilítalo»). Crear y programar en Garmin los entrenamientos revisados de un PDF también desde producción, con la sesión de D5 (credenciales solo en esas rutas) y las mismas protecciones: confirmación, clave de idempotencia, fases guardadas antes de cada llamada y sin borrar. Si Garmin no deja iniciar sesión, no se crea nada. El plan en Garmin (31) sigue solo en el PC. |

## Registro de cambios de la spec

- 15/12/2026: el propietario autoriza la migración y el plan inicial.
- 15/12/2026: inventario en [mapa.md](mapa.md) y tareas en [tasks.md](tasks.md); verificada la fase 1 (T001–T004) y la capacidad (T006).
- 15/12/2026: decisión D1 = A tras comprobar que la API personal de Garmin es de solo lectura y no cubre todo (T005). La enmienda de la constitución que exige queda propuesta en [enmienda-constitucion.md](enmienda-constitucion.md), pendiente de aprobación.
- 15/12/2026: el propietario aprueba la enmienda del principio II («Sí, conéctalo»); constitución 7.0.0, `privacidad.md` y `CLAUDE.md` al día. Modo `amplify` de Python (T042) y su vigilancia en `comprobar.py topologia` (T043).
- 15/12/2026: la rama se despliega en producción de Amplify (solo el login provisional). Amplify no ejecuta Python, así que se propone D2 (Python en Lambda) en [diseno-lambda.md](diseno-lambda.md), pendiente de aprobación.
- 15/12/2026: el propietario aprueba D2. Plan técnico en [plan-lambda.md](plan-lambda.md) y tareas T047–T054 en lugar de T014–T022, pendientes de aprobación del plan.
- 15/12/2026: el propietario aprueba el plan de Lambda («Apruebo el plan»); empieza la implementación (T047).
- 15/12/2026: T047–T050 hechas con sus pruebas focalizadas (entrada de Lambda, rutas del PC en 503, token por SigV4 y 30 operaciones iguales en local y en Lambda). Por decisión del propietario no se pasa la batería completa; queda para antes de integrar.
- 15/12/2026: T051–T053 y T009: plantilla y guía en `infra/` (Lambda privada y rol de mínimo privilegio para Amplify, que solo puede invocar otros servicios en modo `full`), puente en `route.js` con el cliente de Lambda, web en `/panel/` con entrada en `/`, `backend-node/` retirado (T044) y constitución 7.1.0. Sin compilar ni desplegar: T054 espera el permiso del propietario.
- 15/12/2026: el propietario autoriza el despliegue («Sí, despliega»). Pila `garmin-claude-panel` en CloudFormation (Lambda, roles y registros; código en un bucket de S3 privado y cifrado), entorno de producción de Amplify en modo `full` con el rol propio y `GARMIN_LAMBDA_PANEL`, y web desplegada (`odxv3n8q38`). Comprobado: la Lambda lee la base (535 actividades), `/vistas` viaja comprimido, sin sesión todo da 403 y la función no tiene URL ni política pública. Falta la revisión de las 10 pestañas con sesión, que espera a la cuenta (T032).
- 16/12/2026: el propietario entra con su cuenta enlazada (T032). Confirma D5 (sincronizar en producción con usuario y contraseña de Garmin en variables de entorno de producción): constitución 8.0.0 (principio II), `privacidad.md`, `CLAUDE.md`, L5 y L6 de [diseno-lambda.md](diseno-lambda.md) y E4 de [excepciones.md](excepciones.md). Trabajo en la rama `feature/0103-amplify-nube`, porque la PR #101 ya se mezcló. Plan técnico y tareas de US3 pendientes de aprobación; nada implementado ni desplegado.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Estado |
|---|---|---|---|
| P1 | `comprobar.py servidor`: 3 fallos de `test_openapi` porque `docs/openapi-v1.json` no recoge seguimiento ni recálculo (spec 0101); ya fallaban en `main` | T043 | abierto |
| P2 | El merge #100 (0102) llevó la salida de `vite build` a una carpeta temporal, pero `frontend/montaje.py` sigue montando desde `frontend/dist-react`: una compilación nueva no llega al dashboard | arranque del 15/12/2026 | abierto |
- 16/12/2026: el propietario aprueba el plan de la sincronización en producción con las credenciales como variables secretas de Amplify («Apruebo el plan con B»). Hechas T055–T061: credenciales solo en `POST /sync`, sincronización en la Lambda sin guardar tokens, mensajes fijos, freno de 30 min, candado común PC-nube, puente y paquete. Sin desplegar: T062 espera su permiso y las variables.
- 16/12/2026: decisión D6 (leer PDF en la nube con OpenAI). Rama `feature/0103-pdf-nube` desde main; constitución 8.1.0, `privacidad.md` y E4.
- 16/12/2026: decisión D7 (crear y programar entrenamientos del PDF desde la nube). Rama `feature/0103-publicar-nube`; constitución 9.0.0, `privacidad.md`, `CLAUDE.md` y E4.
