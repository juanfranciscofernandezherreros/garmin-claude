/* Arranque del frontend conectado (spec 0089, T020). Pide el dashboard a la API, lo deja donde la página lo lee y
   carga la página. No calcula nada: solo da formato a la hora de lectura. */
(function(){
 'use strict';
 const api=GarminHttp.crearApi();
 const campo=(nombre,valor)=>document.querySelectorAll('[data-campo="'+nombre+'"]').forEach(e=>{e.textContent=valor});
 // «2027-01-02T10:05:00+01:00» → «02/01/2027 10:05», con la hora que dice el backend
 const leida=m=>String(m).replace(/^(\d{4})-(\d\d)-(\d\d)T(\d\d:\d\d).*$/,'$3/$2/$1 $4');
 const cargar=fichero=>new Promise((bien,mal)=>{
  const s=document.createElement('script');
  s.src=fichero;s.onload=bien;
  s.onerror=()=>mal(new Error('Falta un fichero de la página: vuelve a abrirla con «Abrir dashboard.bat».'));
  document.body.append(s);
 });
 function fallo(mensaje){
  // Sin datos no hay filtros ni pie que enseñar
  document.querySelectorAll('header .sub, footer').forEach(e=>{e.hidden=true});
  const caja=document.getElementById('hoy');
  caja.textContent='';
  const h=document.createElement('h2');h.textContent='No se pueden leer los datos';
  const p=document.createElement('p');p.setAttribute('role','alert');p.textContent=mensaje;
  const b=document.createElement('button');b.type='button';b.className='btn';b.textContent='Reintentar';
  b.onclick=()=>location.reload();
  const tarjeta=document.createElement('div');tarjeta.className='card';tarjeta.append(h,p,b);
  caja.append(tarjeta);
 }
 // Una respuesta de otra versión no se interpreta (implementation-decisions.md §7)
 function comprobada(d){
  if(!d||d.version!=='1'||!Array.isArray(d.data)||!d.details||!d.plan)
   throw new Error('La página y el programa no son de la misma versión: vuelve a abrirla con «Abrir dashboard.bat».');
  return d;
 }
 // El dashboard y sus vistas calculadas. Con la marca de lo que ya se tiene, null si nada ha cambiado (spec 0090)
 async function leer(marca,fresco){
  const r=await api.dashboardSiCambia(marca,fresco);
  if(!r)return null;
  const d=r.datos,v=await api.vistas();
  if(!v||!v.views||!Array.isArray(v.views.agenda))
   throw new Error('La página y el programa no son de la misma versión: vuelve a abrirla con «Abrir dashboard.bat».');
  return {d:comprobada(d),vistas:v.views,marca:r.marca};
 }
 async function arrancar(){
  document.getElementById('hoy').innerHTML='<div class="empty">Cargando tus datos…</div>';
  try{
   const {d,vistas,marca}=await leer();
   document.getElementById('dj').textContent=JSON.stringify(d.data);
   document.getElementById('xj').textContent=JSON.stringify(d.details);
   document.getElementById('pj').textContent=JSON.stringify(d.plan);
   document.getElementById('vj').textContent=JSON.stringify(vistas);
   campo('leido',leida(d.generated_at));
   campo('actividades',String(d.data.length));
   window.GarminApp={api,leer,campo,leida,marca,capacidades:d.capabilities||{}};
   // En este orden: la página, lo que cambia al estar conectada y el comportamiento móvil
   for(const f of ['pagina.js','notas.js','comidas.js','dashboard.js','mobile.js'])await cargar(f);
   document.body.dataset.lista='1';  // señal para la regresión: ya está todo cargado
  }catch(e){fallo(e.message)}
 }
 arrancar();
})();
