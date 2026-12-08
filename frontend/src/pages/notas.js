/* Pestaña Notas en el frontend conectado (spec 0089, T020): la página pide igual que siempre y aquí se contesta con
   la API v1. */
(function(){
 'use strict';
 const notas=GarminApp.api.notas;
 notasApi=async function(metodo,ruta,cuerpo){
  const id=Number(String(ruta||'').slice(1));
  try{
   if(metodo==='GET')return await notas.listar();
   if(metodo==='POST')return [await notas.crear(cuerpo)];
   if(metodo==='PATCH')return [await notas.editar(id,cuerpo)];
   return [await notas.borrar(id)];
  }catch(e){throw new NotasError(e.message,e.sinPrograma)}
 };
})();
