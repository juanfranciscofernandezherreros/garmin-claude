/* Operaciones de la API v1 que usa el frontend (spec 0089, T018; contracts/api-v1.md). Se carga después de
   client.js. No calcula nada: pide, guarda y devuelve lo que diga el backend. Sin DOM. */
(function(raiz){
 'use strict';
 const http=typeof module==='object'&&module.exports?require('./client.js'):raiz.GarminHttp;
 const AVISO_NOTAS='Las notas se escriben y se leen en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, esta pestaña no puede guardarlas.';
 const AVISO_COMIDAS='La agenda de comidas se escribe y se lee en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, no puede guardar.';

 function crearApi(cliente){
  const c=cliente||http.crearCliente();
  // Un id que no sea un entero positivo no llega a formar parte de la ruta
  const conId=(base,id)=>{
   if(!Number.isInteger(id)||id<1)throw new http.ApiError('No se ha podido completar.',{code:'id'});
   return base+'/'+id;
  };
  // Notas y comidas tienen las mismas cuatro operaciones; cambia qué campos van en cada cuerpo
  const apuntes=(base,aviso,nuevo,cambio)=>({
   listar:async()=>{
    const d=await c.peticion('GET',base,undefined,aviso);
    if(!d||!Array.isArray(d.items))throw new http.ApiError('Respuesta no válida.',{code:'respuesta'});
    return d.items;
   },
   crear:async datos=>c.peticion('POST',base,nuevo(datos),aviso),
   editar:async(id,datos)=>c.peticion('PATCH',conId(base,id),cambio(datos),aviso),
   borrar:async id=>c.peticion('DELETE',conId(base,id),undefined,aviso),
  });
  return {
   salud:async()=>c.peticion('GET','health'),
   dashboard:async()=>c.peticion('GET','dashboard'),
   dashboardSiCambia:async(marca,fresco)=>c.peticion('GET',fresco?'dashboard?fresco=true':'dashboard',undefined,undefined,{marca}),
   vistas:async()=>c.peticion('GET','vistas'),
   comparacion:async(a,b)=>c.peticion('GET','comparacion?a='+a+'&b='+b),
   sincronizar:async()=>c.peticion('POST','sync'),
   notas:apuntes('notas',AVISO_NOTAS,
    d=>({fecha:d.fecha,texto:d.texto}),
    d=>({texto:d.texto})),
   comidas:apuntes('comidas',AVISO_COMIDAS,
    d=>({fecha:d.fecha,momento:d.momento,texto:d.texto}),
    d=>({momento:d.momento,texto:d.texto})),
  };
 }

 const exporta={crearApi,AVISO_NOTAS,AVISO_COMIDAS};
 if(typeof module==='object'&&module.exports)module.exports=exporta;
 else raiz.GarminHttp=Object.assign(raiz.GarminHttp||{},exporta);
})(typeof globalThis==='object'?globalThis:this);
