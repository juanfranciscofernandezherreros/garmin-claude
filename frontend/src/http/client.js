/* Cliente HTTP del frontend (spec 0089, T018). Solo habla con la API /api/v1/ del backend local: ni base de datos,
   ni Garmin, ni credenciales. Script clásico (se puede incrustar en un HTML) y también módulo de Node para las pruebas.
   El origen de la API se cambia con GARMIN_API_ORIGIN (implementation-decisions.md §1). Sin DOM. */
(function(raiz){
 'use strict';
 const ORIGEN_POR_DEFECTO='http://127.0.0.1:5182';
 const SIN_PROGRAMA='No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat».';
 const AVISO='Esta página necesita el programa del dashboard: ábrelo con «Abrir dashboard.bat» en el ordenador.';
 const NO_VALIDA='Respuesta no válida.';
 const NO_COMPLETADA='No se ha podido completar.';

 // Un solo tipo de error para la interfaz: «message» ya está en español y se puede enseñar tal cual
 class ApiError extends Error{
  constructor(texto,datos){
   super(texto);
   const d=datos||{};
   this.name='ApiError';
   this.code=d.code||'desconocido';
   this.status=d.status||0;
   this.requestId=d.requestId||null;
   this.fieldErrors=d.fieldErrors||null;
   this.sinPrograma=!!d.sinPrograma;
  }
 }

 function crearCliente(opciones){
  const op=opciones||{};
  const origen=String(op.origen||raiz.GARMIN_API_ORIGIN||ORIGEN_POR_DEFECTO).replace(/\/+$/,'');
  const pedir=op.fetch||((url,init)=>raiz.fetch(url,init));
  const protocolo=op.protocolo||(raiz.location&&raiz.location.protocol)||'http:';

  // ruta: relativa a /api/v1/ («notas», «notas/3»). aviso: el texto de la pantalla que pide, si no hay programa
  // condicional ({marca}): devuelve null si nada ha cambiado desde esa marca, y {datos, marca} si ha cambiado
  async function peticion(metodo,ruta,cuerpo,aviso,condicional){
   const texto=aviso||AVISO;
   // Las únicas consultas admitidas: comparar, con dos números, y releer el dashboard
   if(!/^([a-z]+(\/[a-z0-9]+)*|comparacion\?a=\d{1,15}&b=\d{1,15}|dashboard\?fresco=true)$/.test(ruta))throw new ApiError(NO_COMPLETADA,{code:'ruta'});
   // El fichero suelto y las apps del móvil no pueden hablar con el programa
   if(!/^https?:$/.test(protocolo))throw new ApiError(texto,{code:'sin_programa',sinPrograma:true});
   const cabeceras={'X-Notas':'1'};
   if(cuerpo!==undefined)cabeceras['Content-Type']='application/json';
   if(condicional&&condicional.marca)cabeceras['If-None-Match']=condicional.marca;
   let r,d;
   try{r=await pedir(origen+'/api/v1/'+ruta,{method:metodo,headers:cabeceras,cache:'no-store',credentials:'omit',
    body:cuerpo===undefined?undefined:JSON.stringify(cuerpo)})}
   catch(e){throw new ApiError(SIN_PROGRAMA,{code:'sin_conexion',sinPrograma:true})}
   if(condicional&&r.status===304)return null;
   // Sin el programa (otro servidor en ese puerto) no llega JSON
   if(!String(r.headers.get('content-type')||'').includes('application/json'))
    throw new ApiError(texto,{code:'sin_programa',status:r.status,sinPrograma:true});
   try{d=await r.json()}catch(e){throw new ApiError(NO_VALIDA,{code:'respuesta',status:r.status})}
   if(!r.ok){
    const err=d||{};
    throw new ApiError(err.message||NO_COMPLETADA,
     {code:err.code,status:r.status,requestId:err.request_id,fieldErrors:err.field_errors});
   }
   return condicional?{datos:d,marca:r.headers.get('etag')}:d;
  }
  return {origen,peticion};
 }

 const exporta={ApiError,crearCliente,ORIGEN_POR_DEFECTO};
 if(typeof module==='object'&&module.exports)module.exports=exporta;
 else raiz.GarminHttp=Object.assign(raiz.GarminHttp||{},exporta);
})(typeof globalThis==='object'?globalThis:this);
