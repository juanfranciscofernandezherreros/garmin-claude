/* Agenda de comidas en el frontend conectado (spec 0089, T020): la página pide igual que siempre y aquí se contesta
   con la API v1. */
(function(){
 'use strict';
 const comidas=GarminApp.api.comidas;
 comidasApi=async function(metodo,ruta,cuerpo){
  const id=Number(String(ruta||'').slice(1));
  if(metodo==='GET')return comidas.listar();
  if(metodo==='POST')return [await comidas.crear(cuerpo)];
  if(metodo==='PATCH')return [await comidas.editar(id,cuerpo)];
  return [await comidas.borrar(id)];
 };
})();
