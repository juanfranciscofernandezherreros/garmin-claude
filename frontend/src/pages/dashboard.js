/* Dashboard conectado (spec 0089, T020): vuelve a pedir los datos al cambiar de pestaña, como la web actual
   (notas_local.py), y enseña solo lo que la API dice que puede hacer. */
(function(){
 'use strict';
 const app=GarminApp;
 // La API todavía no sincroniza con Garmin (llega con T028): sin esa capacidad no se enseña el botón
 if(!app.capacidades.sincronizar){
  document.querySelector('#sincro').hidden=true;
  document.body.classList.remove('con-sincro');
 }
 const pintar=setTab;
 let ultima=st.tab,solicitud=0;
 const aviso=document.createElement('div');
 aviso.setAttribute('role','status');
 aviso.className='sm';
 aviso.hidden=true;
 document.querySelector('header').after(aviso);
 async function leer(){
  const turno=++solicitud;
  aviso.hidden=false;aviso.textContent='Consultando datos...';
  try{
   const d=app.comprobada(await app.api.dashboard());
   if(turno!==solicitud)return;
   D=d.data;X=d.details;PL=d.plan;
   app.campo('leido',app.leida(d.generated_at));
   app.campo('actividades',String(d.data.length));
   actualizarTextosPlan();actualizarTextosNutricion();
   if(st.tab==='ls')renderChips();
   pintar();
   aviso.hidden=true;
  }catch(e){
   if(turno!==solicitud)return;
   pintar();
   aviso.textContent='No se han podido consultar los datos. Se muestran los ultimos disponibles. ';
   const b=document.createElement('button');b.type='button';b.textContent='Reintentar';b.onclick=leer;aviso.append(b);
  }
 }
 setTab=function(){
  if(st.tab===ultima){pintar();return}
  ultima=st.tab;
  leer();
 };
 const recarga=document.querySelector('#recarga');
 if(recarga)recarga.addEventListener('click',e=>{e.preventDefault();leer()});
})();
