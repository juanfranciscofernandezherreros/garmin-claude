/* Dashboard conectado (specs 0089 a 0091): vuelve a pedir los datos al cambiar de pestaña (si no han cambiado, no
   llegan: spec 0090) y enseña solo lo que la API dice que puede hacer. */
(function(){
 'use strict';
 const app=GarminApp;
 const cabecera=document.querySelector('header');
 // Contradicciones del plan (spec 0063)
 const avisarCoherencia=()=>{
  const previo=document.querySelector('#coherencia');
  if(previo)previo.remove();
  const errores=VISTAS.coherencia||[];
  if(!errores.length)return;
  const a=document.createElement('details');a.id='coherencia';
  const t=document.createElement('summary');t.textContent=`⚠️ El plan tiene ${errores.length} ${errores.length>1?'contradicciones':'contradicción'}`;
  const ul=document.createElement('ul');errores.forEach(x=>{const li=document.createElement('li');li.textContent=x;ul.append(li)});
  a.append(t,ul);cabecera.after(a);
 };
 // El programa se ha actualizado desde que se abrió (spec 0063)
 const avisarReinicio=capacidades=>{
  if(!capacidades.reiniciar||document.querySelector('#reiniciar'))return;
  const a=document.createElement('div');a.id='reiniciar';a.setAttribute('role','alert');
  a.style.cssText='position:fixed;left:12px;right:92px;bottom:12px;z-index:99;padding:10px 14px;border-radius:10px;background:#7c2d12;color:#fff;font:600 14px system-ui,sans-serif';
  a.textContent='El programa del dashboard se ha actualizado: cierra su ventana y vuelve a abrir «Abrir dashboard.bat».';
  document.body.append(a);
 };
 avisarCoherencia();
 avisarReinicio(app.capacidades);
 // Sincronizar con Garmin (spec 0058): botón flotante en todas las pestañas. Sin la capacidad, no se enseña
 const sincro=document.querySelector('#sincro');
 if(app.capacidades.sincronizar){
  sincro.hidden=false;document.body.classList.add('con-sincro');
  const msg=document.querySelector('#sincmsg');
  let quitar;
  const decir=(texto,segundos)=>{clearTimeout(quitar);msg.textContent=texto;if(segundos)quitar=setTimeout(()=>msg.textContent='',segundos*1000)};
  msg.onclick=()=>decir('');
  const nombrar=texto=>{sincro.setAttribute('aria-label',texto);sincro.title=texto};
  sincro.onclick=async()=>{
   sincro.disabled=true;nombrar('Sincronizando…');
   decir('Sincronizando con Garmin… Puede tardar un minuto.');
   try{
    const r=await app.api.sincronizar();
    await leer(true);
    decir('Sincronizado'+String(r.resumen||'').replace(/^Sync OK/,''),12);
   }catch(e){decir(e.message)}
   sincro.disabled=false;nombrar('Sincronizar con Garmin');
  };
 }
 const pintar=setTab;
 let ultima=st.tab,solicitud=0;
 const aviso=document.createElement('div');
 aviso.setAttribute('role','status');
 aviso.className='sm';
 aviso.hidden=true;
 document.querySelector('header').after(aviso);
 // marca: versión de los datos que la página ya tiene; con ella, si nada ha cambiado no llega nada
 let marca=app.marca;
 async function leer(todo){
  const turno=++solicitud;
  aviso.hidden=false;aviso.textContent='Consultando datos...';
  try{
   const nuevo=await app.leer(todo?null:marca,todo);
   if(turno!==solicitud)return;
   if(nuevo){
    const {d,vistas}=nuevo;
    D=d.data;X=d.details;PL=d.plan;ponerVistas(vistas);
    marca=nuevo.marca;
    app.campo('leido',app.leida(d.generated_at));
    app.campo('actividades',String(d.data.length));
    avisarCoherencia();
    avisarReinicio(d.capabilities||{});
   }
   if(st.tab==='ls')renderChips();
   pintar();
   aviso.hidden=true;
  }catch(e){
   if(turno!==solicitud)return;
   pintar();
   aviso.textContent='No se han podido consultar los datos. Se muestran los ultimos disponibles. ';
   const b=document.createElement('button');b.type='button';b.textContent='Reintentar';b.onclick=()=>leer();aviso.append(b);
  }
 }
 setTab=function(){
  if(st.tab===ultima){pintar();return}
  ultima=st.tab;
  leer();
 };
 const recarga=document.querySelector('#recarga');
 if(recarga){recarga.hidden=false;recarga.addEventListener('click',e=>{e.preventDefault();leer(true)})}
})();
