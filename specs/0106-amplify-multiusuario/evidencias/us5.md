# US5 · Cuenta propia: perfil, privacidad, exportación y eliminación (T048–T054)

2026-12-17 · Claude Code · Linux, Python 3.14, PostgreSQL 16 desechable, Node 22, Chrome del sistema. Proveedor,
base y navegador con datos inventados; ningún correo ni borrado real.

| Prueba | Resultado |
|---|---|
| `backend/tests/integration/test_borrado_multiusuario.py` | 5 OK |
| `backend/tests/contract/test_cuenta_0106.py` | 3 OK |
| `test_aislamiento_multiusuario.py` (perfil, privacidad y permiso de salud) | 10 OK |
| `app/_lib/cuenta.test.mjs` | 3 OK (35 de Node en total) |
| `frontend/tests/e2e/cuenta.spec.ts` (1280 y 375 px, axe) y el resto del E2E del panel | 62 OK |

## Cobertura

- **Perfil y privacidad**: solo nombre visible y preferencias de presentación (lista cerrada); `rol` o `email` → 422;
  aceptación o retirada por finalidad, la última vale. Una cuenta ordinaria **no guarda datos de salud** (peso,
  báscula, seguimiento) sin aceptar esa finalidad, y deja de guardarlos al retirarla; la propietaria y el PC, como antes.
- **Exportación**: paginada (200 filas, 50 actividades), lectura coherente (`REPEATABLE READ`), solo la cuenta propia,
  sin `user_id`, sujeto ni tokens; cursor firmado (HMAC del proceso) ligado a la cuenta, la versión de los datos y una
  caducidad de 15 min; cursor de otra cuenta o manipulado → 404; datos cambiados o cursor caducado → 409; se descarga
  en el dispositivo (JSON), sin enlaces ni servicios externos. Reautenticación de los últimos 10 min en el BFF.
- **Eliminación en fases**: confirmación escrita, `Idempotency-Key` y reautenticación reciente. La base marca
  «borrando» (ya no entra), borra todos los datos sin regenerar historial y deja la marca de supresión, en una
  transacción, solo para la cuenta del contexto; el BFF pide al proveedor borrar su usuario y, si lo confirma, quita
  la cuenta interna y el vínculo (idempotente). Si el proveedor falla, la cuenta queda sin acceso y al volver a entrar
  con su contraseña se termina. La cuenta propietaria no se borra por autoservicio (403). Otra cuenta, intacta.
- **Restaurar una copia** no resucita una cuenta suprimida: `garmin.reaplicar_supresiones()` y el alta ve
  `suprimida`.

## Pendiente

- T053: el borrador de privacidad (`privacidad-apertura.md`) necesita la aprobación del propietario (base de
  tratamiento, región, plazos, responsable y contacto) antes de abrir el registro.
- El borrado real en el proveedor (`/auth/delete-user`) y su permiso de administración no se han probado: T057.
- El cursor no está ligado a la sesión del proveedor (sí a la cuenta y a los datos): otra sesión de la misma cuenta
  podría continuar una exportación sin caducar.
