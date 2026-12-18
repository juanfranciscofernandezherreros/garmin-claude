// Desde la raíz, sobre el árbol de partida. No abre conexiones.
import { readFileSync, readdirSync } from 'node:fs';
import assert from 'node:assert/strict';
const leer = ruta => readFileSync(ruta, 'utf8');
const matriz = leer(new URL('../contracts/matriz-operaciones.md', import.meta.url));
const rutas = [...matriz.matchAll(/^\| (\w+) \| `([^`]+)`/gm)].map(([, m, r]) => m+' '+r);
const api = JSON.parse(leer('docs/openapi-v1.json'));
const operaciones = Object.entries(api.paths).flatMap(([ruta, metodos]) =>
  Object.keys(metodos).filter(m => /^(get|put|post|patch|delete|options|head|trace)$/.test(m))
    .map(m => m.toUpperCase()+' '+ruta));
assert.equal(operaciones.length, 35);
assert.deepEqual(operaciones.sort(), rutas.sort());
console.log('# Inventario estático de 0106 · base 583e472\n');
console.log('Las 35 parejas método/ruta coinciden con la [matriz de permisos y efectos](../contracts/matriz-operaciones.md). Los permisos de la matriz son los propuestos. Falta su verificación en ejecución.\n');
console.log('El BFF app/api/v1/[...path]/route.js valida la sesión con el proveedor y restringe por id=1 y username. No retirar esa condición sin el vínculo y las políticas de T008–T018. El login no figura en FastAPI. app/mcp/route.js y app/_lib/mcp.mjs requieren ámbito de propietario y lista de lecturas. El evento privado de Lambda deberá transportar identidad de servidor. La identidad ambiental de connection.py solo es válida localmente.\n');
console.log('POST /recalculo llama a aplicar y puede escribir en Garmin. RUTAS_SOLO_PC limita plan-garmin, sin cubrir ese efecto. Revisar T038 antes de cambiarlo. Separar sync, publicación de PDF e IA. La caché de dashboard_cache.py, las conexiones reutilizadas y los 304 de etagCache.ts por URL requieren aislamiento e invalidación al cambiar sesión. La migración revoca permisos de PUBLIC sobre esquema y funciones. Verificar los privilegios efectivos del proveedor en T057.\n');
console.log('## Referencias de revisión\n');
console.log('Líneas con SQL, ejecución, permisos, disparadores o cachés. Incluye declaraciones parciales y consultas dinámicas por punto de ejecución. La copia y sincronización CLI deben conservar ámbito explícito. Revisar claves globales de actividades, historial de plan al borrar, detalle compacto y permisos de funciones.\n');
function revisar(ruta) {
  const lineas = [];
  leer(ruta).split('\n').forEach((l,i) => {
    if (/\b(SELECT|INSERT|UPDATE|DELETE|TRUNCATE|ALTER|DROP|CREATE|GRANT|REVOKE|REFERENCES|CHECK|BEGIN|COMMIT|ROLLBACK|SET ROLE|COPY|ON CONFLICT)\b|\.(run|execute|executemany)\(|usuario_actual|cache|etag/i.test(l)) lineas.push(i+1);
  });
  console.log('- `'+ruta+'` · '+(lineas.join(', ') || 'sin coincidencia directa'));
}
for (const dir of ['backend/app/repositories','backend/app/cli','backend/app/services','backend/app/api/v1','backend/db/migrations','migrations','app/_lib']) {
  for (const f of readdirSync(dir).sort()) if (/\.(py|sql|mjs)$/.test(f) && !/test|__init__|fixtures/.test(f)) revisar(dir+'/'+f);
}
for (const ruta of ['backend/db/schema.sql','backend/app/lambda_handler.py','app/api/v1/[...path]/route.js','app/mcp/route.js','frontend/src/api/etagCache.ts','frontend/src/api/client.ts']) revisar(ruta);
