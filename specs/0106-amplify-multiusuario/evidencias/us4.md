# US4 · Límites de capacidad y coste (T041–T047)

2026-12-17 · Claude Code · Linux, Python 3.14, PostgreSQL 16 desechable, Node 22. Sin AWS, sin facturación y sin
cuentas reales. **Nada acredita coste 0 €/mes**: es una simulación con topes propuestos.

| Prueba | Resultado |
|---|---|
| `backend/tests/integration/test_admision_cuotas.py` | 7 OK |
| `test_aislamiento_multiusuario.py` (operaciones públicas cerradas o evidencia caducada → 403 para la cuenta ordinaria; la propietaria sigue) | 10 OK |
| `app/_lib/cuotas.test.mjs` y `auth.test.mjs` (límites de login y correo) | OK (32 de Node en total) |
| `backend/tests/unit/test_infra_0106.py` (plantilla y registros sin correos ni IP) | 3 OK |
| `test_lambda.py` (función pública solo para cuentas ordinarias desde la web) | 19 OK |
| `evidencias/medir_p95.py` (3 cuentas a la vez, 300 lecturas en caliente de estado, vistas, notas y peso por la entrada de Lambda) | p95 total 15,8 ms (objetivo ≤ 3 s) |

## Diseño aplicado

- **Admisión atómica en la base** (`garmin.reservar_invocacion`, `reservar_cuotas`): todo o nada, por mes y día UTC,
  global y por cuenta, por minuto y en curso; un intento cuenta entero aunque falle o no se sepa cómo acabó; solo se
  devuelve la plaza «en curso» (caduca sola al minuto). Sin límite configurado vale 0. Si la base falla, no se invoca.
- **Fallo cerrado por defecto**: `operaciones_publicas: false` y sin `evidencia_hasta`; la cuenta propietaria cuenta
  (unidad `propietario`, para conciliar) pero no se bloquea; el MCP pasa por la misma reserva.
- **Defensa en la Lambda**: `cuenta_service.comprobar` exige, para una cuenta ordinaria, operaciones públicas
  abiertas y evidencia vigente (`garmin.operaciones_publicas_abiertas`).
- **Función pública de 15 s** (T043): un alias no puede cambiar el tiempo máximo, así que la plantilla añade una
  segunda función con el mismo paquete, apagada por defecto (`HabilitarPublico=no`), 1024 MB, 15 s, concurrencia
  reservada 4, sin URL ni eventos, que rechaza la cuenta propietaria, el MCP y los secretos. El BFF nunca usa la
  función del propietario (600 s) para una cuenta ordinaria; sin la pública configurada, no invoca nada.
  Cota por invocación pública: 15 s × 1 GB = 15 GB-s de ejecución (más el margen facturable a validar).
- **Correo y abuso**: 20 correos al día en total y 5 intentos por clave cada 15 min (registro, reenvío, recuperar);
  5 entradas fallidas seguidas por correo cada 15 min. Claves opacas (sha256 con la sal del despliegue): ni correos
  ni IP en la base ni en los registros.
- **Cierre y operación** (T045, T046): procedimiento en `infra/README.md` (interruptor, informe operativo sin datos
  personales, apertura solo con autorización). Las alertas no son un corte.

## Pendiente (no se puede acreditar desde el agente)

- Saldo y facturación reales de la cuenta AWS, uso compartido, logs, transferencias y almacenamiento (T058).
- Probar el proveedor y las funciones en un entorno sintético autorizado (T057): límites del proveedor, alta directa
  fuera del BFF, duración facturable real y concurrencia reservada disponible en la cuenta.
- El p95 es local (sin red ni arranque en frío de Lambda) y con cuentas pequeñas; no se ha medido contra AWS.
