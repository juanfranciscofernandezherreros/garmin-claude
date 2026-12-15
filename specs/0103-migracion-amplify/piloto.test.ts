import { createServer } from 'node:http';
import { once } from 'node:events';
import { crearCliente } from '../../frontend/src/api/client';

// Prueba de transporte sin base ni credenciales. No sustituye a la API.
test('el cliente real lee health de Node y las rutas privadas quedan cerradas', async () => {
  const servidor = createServer((req, res) => {
    const salud = req.method === 'GET' && req.url === '/api/v1/health';
    res.writeHead(salud ? 200 : 403, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
    res.end(JSON.stringify(salud ? { status: 'ok', api_version: 'v1' } : { code: 'prohibido', message: 'Acceso denegado.' }));
  });
  servidor.listen(0, '127.0.0.1');
  await once(servidor, 'listening');
  try {
    const addr = servidor.address();
    if (!addr || typeof addr === 'string') throw Error('Sin puerto');
    const cliente = crearCliente('http://127.0.0.1:' + addr.port);
    expect((await cliente.GET('/api/v1/health')).data).toEqual({ status: 'ok', api_version: 'v1' });
    expect((await cliente.GET('/api/v1/notas')).response.status).toBe(403);
  } finally {
    servidor.close();
  }
});
