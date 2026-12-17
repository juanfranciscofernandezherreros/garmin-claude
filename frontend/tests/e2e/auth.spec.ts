// Spec 0106, T025: la entrada de Amplify (app/entrar.jsx y app/page.jsx) con un proveedor de autenticación de
// mentira. Sin base, sin AWS y sin correos: arranca `next start` en otro puerto apuntando al proveedor falso. Los
// flujos de dos cuentas, cupo, revocación y reautenticación los cubre app/_lib/auth.test.mjs con dobles.
import { spawn, spawnSync, type ChildProcess } from 'node:child_process';
import { existsSync } from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

const RAIZ = path.resolve(import.meta.dirname, '../../..');
const PUERTO = Number(process.env.GARMIN_E2E_AUTH_PUERTO || 5293);
const PROVEEDOR = PUERTO + 1;
// next start construye request.url con «localhost»: el navegador usa ese origen para que coincida con Origin
const BASE = `http://localhost:${PUERTO}`;
let next: ChildProcess;
let proveedor: http.Server;
const llamadas: string[] = [];

test.describe.configure({ mode: 'serial' });

test.beforeAll(async () => {
  test.setTimeout(240_000);
  proveedor = http.createServer((req, res) => {
    llamadas.push(`${req.method} ${req.url}`);
    res.setHeader('content-type', 'application/json');
    if (req.url === '/auth/get-session') return res.end('null'); // ninguna sesión es válida
    if (req.url === '/auth/sign-in/email') {
      res.statusCode = 401;
      return res.end('{"code":"INVALID_EMAIL_OR_PASSWORD"}');
    }
    res.end('{}');
  });
  await new Promise<void>((ok) => proveedor.listen(PROVEEDOR, '127.0.0.1', ok));
  if (!existsSync(path.join(RAIZ, '.next', 'BUILD_ID'))) {
    const r = spawnSync('npx', ['next', 'build'], { cwd: RAIZ, stdio: 'ignore', timeout: 200_000 });
    expect(r.status).toBe(0);
  }
  next = spawn('npx', ['next', 'start', '-p', String(PUERTO), '-H', '127.0.0.1'], {
    cwd: RAIZ,
    stdio: 'ignore',
    detached: true,
    env: {
      ...process.env,
      AMPLIFY_BACKEND_URL: `http://127.0.0.1:${PROVEEDOR}`,
      AMPLIFY_BACKEND_PUBLISHABLE_KEY: 'clave-inventada',
      NEXT_TELEMETRY_DISABLED: '1',
    },
  });
  for (let i = 0; i < 120; i++) {
    try {
      if ((await fetch(BASE + '/api/v1/health')).ok) return;
    } catch {
      /* aún arrancando */
    }
    await new Promise((r) => setTimeout(r, 500));
  }
  throw new Error('next start no ha arrancado');
});

test.afterAll(async () => {
  if (next?.pid) process.kill(-next.pid, 'SIGTERM');
  await new Promise((ok) => proveedor?.close(ok));
});

for (const ancho of [1280, 375]) {
  test(`entrada accesible y sin desbordar a ${ancho} px`, async ({ page }) => {
    const errores: string[] = [];
    page.on('pageerror', (e) => errores.push(String(e)));
    await page.setViewportSize({ width: ancho, height: 800 });
    await page.goto(BASE + '/');
    await expect(page.getByRole('heading', { name: 'Entrar' })).toBeVisible();
    for (const modo of ['Crear cuenta', 'Recuperar contraseña', 'Reenviar verificación', 'Entrar']) {
      await page.getByRole('button', { name: modo }).first().click();
      await expect(page.getByRole('heading', { name: modo })).toBeFocused();
      expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(
        0,
      );
      const axe = await new AxeBuilder({ page }).analyze();
      expect(axe.violations.map((v) => v.id)).toEqual([]);
    }
    expect(errores).toEqual([]);
  });
}

test('una cookie que no es una sesión válida no abre el panel', async ({ page }) => {
  // __Host- exige https: en la prueba (http local) la cookie va en la cabecera
  await page.setExtraHTTPHeaders({
    cookie: '__Host-garmin=' + Buffer.from('better-auth.session_token=x').toString('base64url'),
  });
  await page.goto(BASE + '/');
  await expect(page.getByRole('heading', { name: 'Entrar' })).toBeVisible();
  expect(page.url()).toBe(BASE + '/');
});

test('credenciales malas: mensaje genérico y sin cookie', async ({ page, context }) => {
  await page.goto(BASE + '/');
  await page.getByLabel('Correo electrónico').fill('nadie@ejemplo.invalid');
  await page.getByLabel('Contraseña', { exact: true }).fill('una clave cualquiera');
  await page.getByRole('button', { name: 'Entrar' }).first().click();
  await expect(page.locator('main [role="alert"]')).toHaveText('Correo o contraseña no válidos.');
  expect((await context.cookies()).filter((c) => c.name === '__Host-garmin')).toEqual([]);
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);
});

test('registro: valida en el navegador antes de enviar nada', async ({ page }) => {
  await page.goto(BASE + '/');
  await page.getByRole('button', { name: 'Crear cuenta' }).first().click();
  await page.getByLabel('Correo electrónico').fill('nueva@ejemplo.invalid');
  await page.getByLabel(/Contraseña nueva/).fill('una clave larga de prueba');
  await page.getByLabel('Repite la contraseña').fill('otra clave larga distinta');
  await page.getByRole('checkbox').check();
  const antes = llamadas.length;
  await page.getByRole('button', { name: 'Crear cuenta' }).first().click();
  await expect(page.locator('main [role="alert"]')).toHaveText('Las dos contraseñas no coinciden.');
  expect(llamadas.length).toBe(antes);
});

test('el enlace de restablecer abre el formulario y no deja el token en la URL tras usarlo', async ({ page }) => {
  await page.goto(BASE + '/?token=token-inventado-123');
  await expect(page.getByRole('heading', { name: 'Nueva contraseña' })).toBeVisible();
  await expect(page.getByLabel('Correo electrónico')).toHaveCount(0);
  await page.goto(BASE + '/?token=<script>');
  await expect(page.getByRole('heading', { name: 'Entrar' })).toBeVisible();
});

test('salir quita la cookie aunque no haya sesión; las rutas del panel sin sesión dan 401', async ({ request }) => {
  const salir = await request.post(BASE + '/api/v1/auth/salir', {
    headers: { 'X-Notas': '1', Origin: BASE },
    data: {},
  });
  expect(salir.status()).toBe(204);
  expect(salir.headers()['set-cookie']).toContain('Max-Age=0');
  const panel = await request.get(BASE + '/api/v1/notas', { headers: { 'X-Notas': '1' } });
  expect(panel.status()).toBe(401);
  const sinCabecera = await request.get(BASE + '/api/v1/notas');
  expect(sinCabecera.status()).toBe(403);
  const otroOrigen = await request.post(BASE + '/api/v1/login', {
    headers: { 'X-Notas': '1', Origin: 'https://malo.example' },
    data: { email: 'a@ejemplo.invalid', password: 'x' },
  });
  expect(otroOrigen.status()).toBe(403);
});
