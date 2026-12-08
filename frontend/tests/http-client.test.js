// Pruebas del cliente HTTP (spec 0089, T018). Con un fetch de mentira: sin red, sin base y sin datos reales.
// Se ejecutan con: node --test frontend/tests/http-client.test.js
'use strict';
const test=require('node:test');
const assert=require('node:assert');
const {ApiError,crearCliente}=require('../src/http/client.js');
const {crearApi,AVISO_NOTAS}=require('../src/http/api.js');

const respuesta=(cuerpo,status=200,tipo='application/json')=>({
 ok:status<300,status,
 headers:{get:n=>n.toLowerCase()==='content-type'?tipo:null},
 json:async()=>{if(typeof cuerpo==='string')return JSON.parse(cuerpo);return cuerpo},
});
// Guarda cada llamada y responde lo que se le diga
function falso(contesta){
 const llamadas=[];
 const fetch=async(url,init)=>{llamadas.push({url,init});return contesta()};
 return {llamadas,api:crearApi(crearCliente({fetch}))};
}
const falla=async(promesa)=>{
 try{await promesa}catch(e){assert.ok(e instanceof ApiError);return e}
 assert.fail('debía fallar');
};

test('cada operación va a su ruta de /api/v1/ con su método y su cuerpo',async()=>{
 const {llamadas,api}=falso(()=>respuesta({items:[]}));
 await api.salud();
 await api.dashboard();
 await api.notas.listar();
 await api.notas.crear({fecha:'2026-01-02',texto:'a',sobra:1});
 await api.notas.editar(3,{texto:'b',fecha:'2026-01-02'});
 await api.notas.borrar(3);
 await api.comidas.listar();
 await api.comidas.crear({fecha:'2026-01-02',momento:2,texto:'c'});
 await api.comidas.editar(4,{momento:5,texto:'d'});
 await api.comidas.borrar(4);
 const base='http://127.0.0.1:5182/api/v1/';
 assert.deepStrictEqual(llamadas.map(l=>[l.init.method,l.url.replace(base,''),l.init.body&&JSON.parse(l.init.body)]),[
  ['GET','health',undefined],
  ['GET','dashboard',undefined],
  ['GET','notas',undefined],
  ['POST','notas',{fecha:'2026-01-02',texto:'a'}],
  ['PATCH','notas/3',{texto:'b'}],
  ['DELETE','notas/3',undefined],
  ['GET','comidas',undefined],
  ['POST','comidas',{fecha:'2026-01-02',momento:2,texto:'c'}],
  ['PATCH','comidas/4',{momento:5,texto:'d'}],
  ['DELETE','comidas/4',undefined],
 ]);
 for(const l of llamadas){
  assert.strictEqual(l.init.headers['X-Notas'],'1');
  assert.strictEqual(l.init.credentials,'omit');
  assert.strictEqual('Content-Type' in l.init.headers,l.init.body!==undefined);
 }
});

test('las listas devuelven los elementos y rechazan una forma inesperada',async()=>{
 const bien=falso(()=>respuesta({items:[{id:1}]}));
 assert.deepStrictEqual(await bien.api.notas.listar(),[{id:1}]);
 const mal=falso(()=>respuesta([{id:1}]));
 assert.strictEqual((await falla(mal.api.notas.listar())).message,'Respuesta no válida.');
});

test('el error de la API conserva mensaje, código, estado y campos',async()=>{
 const {api}=falso(()=>respuesta({code:'validacion',message:'Revisa los datos.',request_id:'abc',field_errors:{texto:'falta'}},422));
 const e=await falla(api.notas.crear({}));
 assert.deepStrictEqual([e.message,e.code,e.status,e.requestId,e.fieldErrors,e.sinPrograma],
  ['Revisa los datos.','validacion',422,'abc',{texto:'falta'},false]);
});

test('sin programa, sin JSON y con JSON roto se dice en español',async()=>{
 const caido=crearApi(crearCliente({fetch:async()=>{throw new TypeError('Failed to fetch')}}));
 const a=await falla(caido.notas.listar());
 assert.match(a.message,/No responde el programa/);
 assert.strictEqual(a.sinPrograma,true);
 const otro=falso(()=>respuesta('<html>',200,'text/html'));
 const b=await falla(otro.api.notas.listar());
 assert.deepStrictEqual([b.message,b.sinPrograma],[AVISO_NOTAS,true]);
 const roto=falso(()=>respuesta('{',200));
 assert.strictEqual((await falla(roto.api.dashboard())).message,'Respuesta no válida.');
});

test('el fichero suelto no llama a la red',async()=>{
 let llamadas=0;
 const api=crearApi(crearCliente({protocolo:'file:',fetch:async()=>{llamadas++}}));
 const e=await falla(api.notas.listar());
 assert.deepStrictEqual([e.message,e.sinPrograma,llamadas],[AVISO_NOTAS,true,0]);
});

test('no sale de /api/v1/ ni admite ids que no sean enteros positivos',async()=>{
 const {llamadas,api}=falso(()=>respuesta({}));
 for(const id of ['1','../plan',0,-1,1.5,null])await falla(api.notas.borrar(id));
 const cliente=crearCliente({fetch:async()=>respuesta({})});
 for(const ruta of ['../datos','/notas','notas?x=1','http://example.test'])await falla(cliente.peticion('GET',ruta));
 assert.strictEqual(llamadas.length,0);
});

test('comparar pide las dos actividades y no admite otra consulta',async()=>{
 const urls=[];
 const cliente=crearCliente({fetch:async url=>{urls.push(url);return respuesta({})}});
 await crearApi(cliente).comparacion(12,34);
 assert.ok(urls[0].endsWith('/api/v1/comparacion?a=12&b=34'));
 for(const ruta of ['comparacion?a=1&b=x','comparacion?a=1&b=2&c=3','dashboard?a=1&b=2'])
  await assert.rejects(cliente.peticion('GET',ruta),ApiError);
});

test('el origen de la API se puede configurar',async()=>{
 assert.strictEqual(crearCliente({origen:'http://localhost:6000/'}).origen,'http://localhost:6000');
 globalThis.GARMIN_API_ORIGIN='http://127.0.0.1:6001';
 try{assert.strictEqual(crearCliente().origen,'http://127.0.0.1:6001')}
 finally{delete globalThis.GARMIN_API_ORIGIN}
});

test('el dashboard condicional manda la marca y sin cambios no trae nada (spec 0090)',async()=>{
 const con=(estado,marca)=>({ok:estado<300,status:estado,
  headers:{get:n=>n.toLowerCase()==='etag'?marca:'application/json'},json:async()=>({version:'1'})});
 let siguiente=con(200,'"a1"');
 const {llamadas,api}=falso(()=>siguiente);
 assert.deepStrictEqual(await api.dashboardSiCambia(null),{datos:{version:'1'},marca:'"a1"'});
 siguiente=con(304,'"a1"');
 assert.strictEqual(await api.dashboardSiCambia('"a1"'),null);
 siguiente=con(200,'"b2"');
 await api.dashboardSiCambia(null,true);
 assert.deepStrictEqual(llamadas.map(l=>[l.url.split('/api/v1/')[1],l.init.headers['If-None-Match']]),
  [['dashboard',undefined],['dashboard','"a1"'],['dashboard?fresco=true',undefined]]);
});
