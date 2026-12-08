// Los filtros de periodo y tipo solo afectan a Entrenamientos
// ir a una pestaña desde un enlace de la página
function irA(t){st.tab=t;setTab();scrollTo({top:0,behavior:'instant'})}
function setTab(){document.querySelectorAll('#tabs button').forEach(b=>{const on=b.dataset.t===st.tab;b.classList.toggle('on',on);if(on)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});['hoy','rs','ag','rd','ls','pl','ar','nu','no','ps'].forEach(t=>$('#'+t).hidden=st.tab!==t);$('#chips').hidden=$('#rng').hidden=st.tab!=='ls';({hoy:renderHoy,rs:renderRs,ag:renderAg,rd:renderRd,ls:renderLs,pl:renderPl,ar:renderAr,nu:renderNu,no:renderNo,ps:renderPs})[st.tab]()}
function renderChips(){const TP=tiposPeriodo(st.range);  // ui/actividad.js (spec 0034)
 $('#chips').innerHTML=`<button class="chip ${st.type==='all'?'on':''}" data-t="all">Todos <em>${TP.total}</em></button>`+TP.tipos.map(([t,n])=>`<button class="chip ${st.type===t?'on':''}" data-t="${t}"><i style="background:${ti(t)[2]}"></i>${ti(t)[0]} <em>${n}</em></button>`).join('');
 document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{st.type=b.dataset.t;renderChips();setTab()})}
addEventListener('scroll',()=>$('header.topbar').classList.toggle('sc',scrollY>4),{passive:true});// sombra del menú al bajar (spec 0026)
// botón ☰ (spec 0028): en pantallas estrechas despliega el menú; se cierra al elegir, con clic fuera y con Escape
function navMenu(abrir){const hd=$('header.topbar'),tg=$('#navtg');hd.classList.toggle('open',abrir);tg.setAttribute('aria-expanded',abrir);tg.setAttribute('aria-label',abrir?'Cerrar el menú':'Abrir el menú')}
$('#navtg').onclick=e=>{e.stopPropagation();navMenu(!$('header.topbar').classList.contains('open'))};
document.addEventListener('click',e=>{if($('header.topbar').classList.contains('open')&&!e.target.closest('header.topbar'))navMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('header.topbar').classList.contains('open')){navMenu(false);$('#navtg').focus()}});
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>{navMenu(false);st.tab=b.dataset.t;setTab();scrollTo({top:0,behavior:'instant'})});// al cambiar de pestaña, arriba de golpe (spec 0008)
document.querySelectorAll('#rng button').forEach(b=>b.onclick=()=>{st.range=+b.dataset.r;document.querySelectorAll('#rng button').forEach(x=>x.classList.toggle('on',x===b));st.type='all';renderChips();setTab()});
/* tema claro / oscuro / automático (preferencia local del navegador) */
(()=>{const r=document.documentElement,b=$('#theme'),seq=['','light','dark'],sv=d=>`<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`,
 lab={'':sv('<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/>'),'light':sv('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),'dark':sv('<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>')};// iconos del tema (spec 0030)
 let t='';try{t=localStorage.getItem('theme')||''}catch(e){}
 const ap=()=>{if(t)r.dataset.theme=t;else delete r.dataset.theme;b.innerHTML=lab[t];b.title='Tema: '+(t||'automático')};ap();
 b.onclick=()=>{t=seq[(seq.indexOf(t)+1)%3];try{localStorage.setItem('theme',t)}catch(e){}ap();setTab()}})();
renderChips();setTab();
// Servido por notas_local.py (spec 0049): enlace para volver a leer Supabase
if(location.protocol.startsWith('http'))$('#recarga').hidden=false;
// Sincronizar con Garmin desde la página (spec 0058): botón flotante azul, abajo a la derecha, en todas las pestañas.
// Solo con notas_local.py (http con puerto); la APK de Cordova se sirve como https://localhost y no puede sincronizar
(()=>{const b=$('#sincro'),msg=$('#sincmsg'),CLAVE='sincro-resumen';
 if(!(location.protocol==='http:'&&location.port))return;
 b.hidden=false;document.body.classList.add('con-sincro');
 // Contradicciones del plan (spec 0063): solo en el dashboard del ordenador
 const errores=coherencia(iso(new Date()));
 if(errores.length){const a=document.createElement('details');a.id='coherencia';
  const t=document.createElement('summary');t.textContent=`⚠️ El plan tiene ${errores.length} ${errores.length>1?'contradicciones':'contradicción'}`;
  const ul=document.createElement('ul');errores.forEach(x=>{const li=document.createElement('li');li.textContent=x;ul.append(li)});
  a.append(t,ul);document.querySelector('header').after(a)}
 let quitar;const aviso=(texto,segundos)=>{clearTimeout(quitar);msg.textContent=texto;if(segundos)quitar=setTimeout(()=>msg.textContent='',segundos*1000)};
 msg.onclick=()=>aviso('');
 try{const r=sessionStorage.getItem(CLAVE);if(r){aviso(r,12);sessionStorage.removeItem(CLAVE)}}catch(e){}
 b.onclick=async()=>{b.disabled=true;b.setAttribute('aria-label','Sincronizando…');b.title='Sincronizando…';
  aviso('Sincronizando con Garmin… Puede tardar un minuto.');
  let texto;
  try{const r=await fetch('api/sincronizar',{method:'POST',headers:{'X-Notas':'1'}});
   const d=(r.headers.get('content-type')||'').includes('application/json')?await r.json():{};
   if(r.ok){texto='Sincronizado'+String(d.resumen||'').replace(/^Sync OK/,'');
    try{sessionStorage.setItem(CLAVE,texto)}catch(e){}
    location.href=location.pathname+'?fresco=1';return}
   texto=d.error||'No se ha podido sincronizar.'}
  catch(e){texto='No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat».'}
  aviso(texto);b.disabled=false;b.setAttribute('aria-label','Sincronizar con Garmin');b.title='Sincronizar con Garmin'}})();
