// Spec 0106, T021: la configuración de autenticación versionada (no se despliega desde aquí).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { CLAVE_MAX, CLAVE_MIN } from './auth.mjs';

function jsonc(ruta) {
  const texto = readFileSync(new URL(ruta, import.meta.url), 'utf8');
  return JSON.parse(texto.replace(/^\s*\/\/.*$/gm, ''));
}

test('correo y contraseña con verificación obligatoria y registro abierto en el proveedor', () => {
  const auth = jsonc('../../amplify.jsonc').backend.auth;
  assert.deepEqual(Object.keys(auth).sort(), ['appName', 'emailAndPassword', 'emailVerification'],
                   'sin proveedores sociales, enlaces mágicos ni otros métodos de alta');
  const e = auth.emailAndPassword;
  assert.equal(e.enabled, true);
  assert.equal(e.requireEmailVerification, true);
  assert.equal(e.disableSignUp, false, 'registro abierto por defecto (decisión del propietario del 18/12)');
  assert.equal(e.autoSignIn, false, 'sin sesión antes de verificar');
  assert.equal(e.minPasswordLength, CLAVE_MIN);
  assert.equal(e.maxPasswordLength, CLAVE_MAX);
  assert.ok(auth.emailVerification.sendOnSignUp && auth.emailVerification.expiresIn <= 3600);
});
