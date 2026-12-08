/* ---------- NUTRICIÓN ---------- */
// Calendario y comida del día elegido. Vienen ya calculados.
// foco: selector del botón que debe conservar el foco al repintar (para usarlo con el teclado)
function pintarCalNu(foco){
 const el=$('#ncal'),today=iso(new Date()),C=VISTAS.calendarioComidas;
 if(!C){el.innerHTML='<div class="empty">El plan no tiene días.</div>';return}
 const esc=t=>t.replace(/</g,'&lt;');
 const claves=Object.keys(C.dias).sort(),inicial=C.dias[today]?today:claves.find(k=>k>today)||claves.at(-1);
 if(!C.dias[st.nd])st.nd=inicial;
 if(!C.meses.some(m=>m.mes===st.nm))st.nm=st.nd.slice(0,7);
 const i=C.meses.findIndex(m=>m.mes===st.nm),m=C.meses[i],D1=C.dias[st.nd],c=comidaDe(st.nd,today);
 const celda=x=>!x?'<span></span>':`<button type="button" data-d="${x.fecha}" class="${x.fecha===st.nd?'sel ':''}${x.fecha===today?'hoy':''}" ${x.col?`style="border-top-color:${x.col}"`:'disabled'} aria-label="${x.etiqueta}" aria-pressed="${x.fecha===st.nd}"${x.fecha===today?' aria-current="date"':''}><b>${x.dia}</b><small>${x.tipo||'–'}</small></button>`;
 el.innerHTML=`<div class="ncw"><div>`+
  `<div class="ncn"><button type="button" class="btn" data-m="-1" aria-label="Mes anterior" ${i?'':'disabled'}>‹</button><b aria-live="polite">${m.titulo}</b><button type="button" class="btn" data-m="1" aria-label="Mes siguiente" ${i<C.meses.length-1?'':'disabled'}>›</button><button type="button" class="btn" data-hoy="1">Hoy</button></div>`+
  `<div class="ncal">${['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'].map(x=>`<i>${x}</i>`).join('')}${m.semanas.flat().map(celda).join('')}</div>`+
  `<div class="slg">${C.leyenda.map(([col,n])=>`<span><i style="background:${col}"></i>${n}</span>`).join('')}</div></div>`+
  `<div class="ncd" style="border-left:4px solid ${c.col}" aria-live="polite"><b style="font-size:18px">${D1.titulo}</b><div class="sm">${c.tipo} · ${esc(D1.sesion)}</div>`+
  `<div class="kp">${c.kp.map(([b,t])=>`<div><b>${b}</b><span>${t}</span></div>`).join('')}</div>`+
  (c.sinDeficit?`<div class="sm">➕ ${c.sinDeficit}</div>`:'')+`${pasosSesion(c.menu,c.col)}<div class="sm" style="margin-top:8px">${c.aviso}</div></div></div>`;
 const repintar=f=>pintarCalNu(f);
 el.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{st.nd=b.dataset.d;repintar(`[data-d="${st.nd}"]`)});
 el.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{st.nm=C.meses[i+ +b.dataset.m].mes;repintar(`[data-m="${b.dataset.m}"]:not(:disabled),[data-hoy]`)});
 el.querySelector('[data-hoy]').onclick=()=>{st.nd=inicial;st.nm=st.nd.slice(0,7);repintar('[data-hoy]')};
 if(foco)el.querySelector(foco)?.focus()}
// Artículos (spec 0065). st.art: el que se está leyendo. Todo el texto del plan se pinta escapado
