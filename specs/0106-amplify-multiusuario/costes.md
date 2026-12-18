# Control de costes y puerta de apertura — 0106

Fecha 2026-12-17. Propuesta de diseño a aprobar; precios públicos y simulación matemática, no lectura de la cuenta AWS ni presupuesto garantizado. Objetivo del propietario: coste total 0 €/mes, sin activar servicios de pago.

## Inventario económico

| Recurso | Situación | Tratamiento |
|---|---|---|
| Amplify Basic | 0 USD/mes de cuota; 5 vCPU-h y 400 GB-h de hosting, 1M solicitudes CDN, 100 GB transferencia; 100 BCU-h por backend y 1 GB-mes por rama (2 GB-mes por cuenta) | Mantener Basic, sin excedentes ni upgrade; cuotas compartidas donde aplique. La capacidad puede suspenderse; aceptar indisponibilidad, no pagar por continuidad |
| PostgreSQL y autenticación nativos | Incluidos en plan Basic; correos del remitente compartido aprox. 100/día UTC por cuenta/región/backend conjunto | No comprar RDS ni Cognito externo, SES o SMTP. Cuotas y cierre en proveedor; controlar también llamadas directas al backend |
| Lambda privada existente | Facturación independiente en solicitudes y GB-segundo; nivel gratuito publicado 1M solicitudes y 400 000 GB-s/mes, compartido según términos aplicables | Reservar antes de invocar, incluyendo propietario/MCP; comprobar cuota disponible real, otras funciones y arquitectura. No provisioned concurrency, nuevos endpoints públicos ni bucles |
| Registros y almacenamiento de despliegue | CloudWatch/S3 existentes en infra 0103; facturación y cuotas propias | Mantener retención existente como máximo, logs mínimos sin salud, revisar ingestión/almacenamiento, tamaño y versiones; no nuevos servicios ni logging detallado |
| Transferencias AWS y artefactos | Capacidad y reglas por servicio/región | Medir y reservar margen; no copias cloud adicionales, ni builds sin necesidad, ni pagos por tráfico |
| OpenAI / Garmin | Uso personal existente y sujetos a sus condiciones; OpenAI puede facturar | No invocar desde cuentas públicas. Sin cambios en autorización del propietario y sin afirmar que el uso previo es gratuito |
| Android/iOS y tiendas | Trabajo 0105; generación y publicación pueden tener costes | No incluido, no abrir cuentas/tiendas ni contratar firma/distribución desde 0106 |

Fuentes: [precios Amplify](https://aws.amazon.com/amplify/pricing/), [límites](https://docs.aws.amazon.com/amplify/latest/userguide/pricing.html), [correo integrado](https://docs.aws.amazon.com/amplify/latest/userguide/backend-auth-email.html), [cuotas](https://docs.aws.amazon.com/amplify/latest/userguide/quotas-chapter.html), [Lambda](https://aws.amazon.com/lambda/pricing/). AWS Budgets notifica con retraso posible; [documentación](https://docs.aws.amazon.com/cost-management/latest/userguide/bcm-lite-view-budget.html). Las reglas personalizadas de rate limiting y CAPTCHA de WAF no están en Basic; no activarlas ni prometerlas.

## Límites iniciales propuestos (ajustar solo con evidencia y aprobación)

| Límite | Propuesta conservadora | Aplicación |
|---|---|---|
| Registro | Deshabilitado en proveedor y BFF por defecto | `disableSignUp` y opciones de alta alternativas apagadas; interruptor del BFF; la reapertura requiere autorización |
| Cuentas públicas activadas | 10 como piloto inicial; propietario no consume cupo | Transacción única que cuenta/reserva hueco sin condiciones de carrera; cuenta verificada no admitida no recibe identidad activa |
| Alta/reenvío/reset | <= 20 solicitudes admitidas de correo/día UTC globales por BFF, <= 5 intentos por 15 min por clave de abuso; login <= 5 intentos fallidos/15 min | Contadores persistentes, TTL y claves no reversibles adecuadamente protegidas; respuestas genéricas, `Retry-After`, proveedor también debe limitar. El máximo de correos del proveedor puede compartirse y un acceso directo puede saltar el BFF |
| Almacenamiento | Cerrar nuevas altas/escrituras que incrementen uso al 60 % del límite de rama/cuenta medido, conservar margen para índices/migraciones/gestión de derechos | Medición de ocupación real y estimación conservadora por usuario y operación; no bloquear eliminación por cuota de crecimiento |
| Solicitudes públicas a Lambda | Tope piloto propuesto 4 000/mes UTC, 400/mes por persona, con ajustes a la disponibilidad real | Todas las invocaciones pasan por admisión atómica; reserva para timeout, memoria, solicitudes, transferencia y logs; no reintentar sin reserva nueva |
| Ráfagas y concurrencia | 2 invocaciones públicas en curso por usuario, máximo global propuesto 4; 10/min por usuario | Reservas con vencimiento superior al timeout duro; respuestas 429; preferir concurrencia reservada solo si está incluida y no penaliza al propietario; no confundirla con límite mensual |
| Vigilancia Amplify | Umbral preventivo propuesto 60 % de cada dimensión mensual, no solo almacenamiento | Cerrar altas/clientes nuevos si no hay evidencias recientes; aceptar pausas/capacidad agotada sin cambio a plan de pago |

Cifras son **propuestas de seguridad**, no promesa de capacidad o de gratuidad. No aplicar en producción hasta medir los consumos existentes. No contratar recursos para recoger métricas: utilizar las consolas/mediciones incluidas disponibles al propietario o un snapshot manual verificado, con caducidad y validación fail-closed. No registrar información de facturación sensible en repositorio.

## Límite real de la Lambda existente

`infra/template.yaml` fija memoria 1024 MB, timeout 600 s (sincronización del propietario). Una invocación puede consumir hasta 600 GB-s solo en duración de handler, sin contar cualquier tiempo facturable adicional. Con esa cota, reservar 4 000 peticiones exigiría 2 400 000 GB-s: excedería el tramo gratuito publicado. Por eso no se habilita esa cifra usando el timeout actual.

Diseño preferido: evaluar versiones/alias de **la misma función privada**, sin servicio adicional ni concurrencia provisionada; versión de propietario conserva 600 s, versión pública de operaciones autorizadas tiene timeout duro propuesto 15 s, 1024 MB, mismo paquete Python, sin operaciones de integración ni secretos. Publicar versiones exige comprobar config/artefactos y continuidad de alias propietario con aprobación separada; si el mecanismo no es viable sin nuevo gasto o interrupción, no se abre el piloto. La IAM del BFF solo invoca los destinos exactos ya autorizados, nunca uno escogido por el cliente. Por petición pública, reserva inicial conservadora de 20 GB-s (15 s de handler más margen provisional para facturación adicional, **a validar** con límites/documentación/mediciones; si no existe cota válida no se habilita). 4 000 × 20 = 80 000 GB-s, ilustración del 20 % del nivel gratuito publicado, no evidencia de saldo disponible. La reserva final utiliza las cotas comprobadas más margen, no la media observada.

## Contabilidad y fallo seguro

1. **Precondición**: el propietario confirma plan, uso compartido vigente, factura y cuotas de todos los servicios. Las reservas públicas se calculan con capacidad restante acreditada menos margen de seguridad y reserva para uso previo/propietario/MCP y otras funciones de la cuenta. No almacenar credenciales ni imprimir facturas. Si no se conoce consumo corriente o cualquier servicio facturable carece de límite razonable aceptado, `registro_publico=false` y no se permiten nuevas invocaciones de tercero.
2. **Antes de llamar**: transacción serializable o actualización condicional atómica de límites globales y de usuario/acción. Reservar la cota superior por intento; no deducir saldo a partir de éxito HTTP. Ante timeout o resultado incierto, computar reserva completa. Si hay reintento explícito admite una nueva reserva. Compuerta única para el BFF y MCP; no confiar en contador en memoria de Next.js/Lambda. Sin operaciones externas facturables desde cuentas públicas por diseño.
3. **Ejecución**: timeout duro del destino, tamaño de payload/respuesta actuales y paginación, límites de memoria y concurrencia, logs acotados. Cualquier bypass del BFF (invocador IAM adicional, data API directa, accesos sin cuota) se prueba y bloquea; el endpoint de auth del proveedor mantiene sus propios límites y cierre. Si no se puede impedir crear identidades de proveedor al margen del cupo de producto, evaluar su coste/espacio; no conceder acceso ni afirmar límite de altas del proveedor no probado.
4. **Verificación periódica por operador**: los límites contables son por ventana UTC; reconciliar consumo real con margen y evitar liberar reservas dudosas; al inicio de periodo no asumir disponibles sin evidencia renovada. No programar agentes ni automatizaciones de pago. Si las métricas son atrasadas/indeterminadas, cerrar admisión y nuevas invocaciones facturables; owner recibe estado no sensible y el propietario revisa.
5. **Kill switch**: cerrar altas en proveedor (configuración de backend) y en BFF, bloquear invocaciones públicas desde BFF y Lambda. No dar por suficiente quitar botón de alta. Mantener acceso a mecanismos no facturables de gestión de cuenta y procedimiento de derechos por operador; preservar datos y sesiones de propietario según la política aprobada. No cambiar plan automáticamente.

## Puerta de gasto antes de exposición real

| Comprobación | Criterio | Estado actual |
|---|---|---|
| Plan Basic y cuotas cuenta | Factura, planes, excedentes y coste real de recursos existentes comprobados por propietario | Pendiente |
| Autenticación | Cuotas, cierre real, alta directa, reset y revocación con doble/preview | Pendiente |
| Lambda limitada | Alias/timeout duro, invocadores, reserva máxima, no reintentos ocultos | Pendiente |
| Otros costes AWS | Logs, almacenamiento, transferencias, despliegues y otros consumidores de cuota | Pendiente |
| Pruebas de límites | Carrera simultánea, agotamiento, fallo contador, error Lambda, overflow, bypass | Pendiente |
| Protección del propietario | Reserva previa, coste de su uso existente considerado y ninguna operación nueva sobre su cuenta | Pendiente |
| Auditoría y aprobación | Evidencia verificable, revisión independiente y autorización piloto | Pendiente |

**Conclusión económica**: Amplify Basic tiene cuota fija cero, no prueba que la cuenta AWS completa pueda tener coste cero perpetuo. Lambda y servicios auxiliares pueden facturar; las notificaciones no son un bloqueo universal de facturación. Si se exige una garantía absoluta y los controles anteriores no la acreditan, se mantiene el registro cerrado y el plan se revisa con el propietario. No se cambia a Pro ni se contratan nuevas ofertas de pago.
