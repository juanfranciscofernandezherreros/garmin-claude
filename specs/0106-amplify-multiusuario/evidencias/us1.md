# US1 · Registro, entrada y sesión (T020–T025)

2026-12-17 · Claude Code · Linux, Node 22, Chrome del sistema (Playwright con `PLAYWRIGHT_CHANNEL=chrome`), Python 3.14
y PostgreSQL 16 desechable. Proveedor de autenticación, base y correos de mentira: ningún alta, correo ni sesión real.

| Prueba | Resultado |
|---|---|
| `node --test app/_lib/*.test.mjs` (incluye `auth.test.mjs` y `configuracion.test.mjs`) | 26 OK |
| `npm run test:e2e:auth` en `frontend/` (`next start` + proveedor falso) | 7 OK, escritorio y 375 px, axe sin violaciones |
| `test_identidades_0106` (admisión y `estado_admision` con el rol `garmin_puente`) | 6 OK |

## Qué queda cubierto

- Registro con respuesta genérica (202) igual para correo nuevo o repetido, sin cookie hasta verificar, entrada estricta
  (campos de más como `rol` o `user_id`, contraseña de menos de 12 o más de 128 caracteres, correo no válido),
  registro cerrado o sin hueco (503) sin llamar al proveedor, límite (429) y proveedor caído (503).
- Entrada: credenciales malas o cuenta inexistente con el mismo 401 genérico; cuenta sin verificar → 403 y la sesión del
  proveedor se cierra; alta cerrada o cupo agotado → 503 sin cookie; una cuenta ya admitida entra con el registro
  cerrado; una segunda entrada no crea otra cuenta; la cookie `__Host-garmin` es `HttpOnly; Secure; SameSite=Strict`
  y solo guarda la cookie de sesión del proveedor.
- Sesión comprobada en servidor en cada petición y en `app/page.jsx` (una cookie inventada no abre el panel);
  sin sesión, 401 y se quita la cookie; salir revoca en el proveedor y quita la cookie; una cookie revocada no vale.
- Reenviar verificación y recuperar: 202 genéricos, retorno a una ruta propia de lista cerrada, sin aceptar
  `redirectTo` del cliente; restablecer con token caducado → 422 genérico; el token sale de la URL tras usarlo.
- Reautenticar: solo con sesión y la contraseña de la misma cuenta; no acepta `fresh` del cliente; deja una sesión
  reciente (10 min) para exportar o borrar.
- Configuración versionada (`amplify.jsonc`): solo correo y contraseña, verificación obligatoria, `disableSignUp`,
  sin inicio automático. **No se ha desplegado.**

## Pendiente y avisos

- Antes de desplegar: comprobar que el correo de la cuenta propietaria está verificado en el proveedor. Con
  `requireEmailVerification` y la comprobación `emailVerified` del BFF, una cuenta sin verificar no entra.
- La prueba con el proveedor real (correos, enlaces, latencia de revocación de hasta 30 s) es T057 y necesita
  autorización; el límite de intentos (`limitar`) se conecta a las cuotas en US4 (T044).
- `next start` construye el origen con `localhost`: la prueba E2E usa ese origen (en Amplify es el dominio propio).
- Tema: la entrada usa el fondo oscuro del layout existente; no tiene tema claro (como antes de 0106).
