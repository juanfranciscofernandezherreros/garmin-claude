function bloqueArticulo(b){
 if(b.tipo==='apartado')return `<h3>${escN(b.texto)}</h3>`;
 if(b.tipo==='parrafo')return `<p>${escN(b.texto)}</p>`;
 if(b.tipo==='lista')return `<ul>${b.elementos.map(x=>`<li>${escN(x)}</li>`).join('')}</ul>`;
 // Cada fila es una ficha: se lee igual de bien en el móvil, sin tablas anchas
 if(b.tipo==='tabla')return `<div class="artf">${b.filas.map(f=>`<div><b>${escN(f[0])}</b>${f.slice(1).map((c,i)=>`<span><span class="sm">${escN(b.cabecera[i+1])}</span> ${escN(c)}</span>`).join('')}</div>`).join('')}</div>`;
 if(b.tipo==='fechas')return `<div class="artd"><span class="sm">${escN(b.titulo)}</span>${b.dias.length?b.dias.map(d=>`<button type="button" class="back" data-d="${d.fecha}" title="Ver la sesión">${d.fecha.slice(8)}/${d.fecha.slice(5,7)} · ${escN(d.label)}</button>`).join(''):'<span class="sm">No hay ninguno en el calendario.</span>'}</div>`;
 return ''}
function renderAr(){
 const el=$('#ar'),A=st.art&&VISTAS.articulos.find(a=>a.id===st.art);
 if(A){el.innerHTML=`<div class="grid"><article class="card c12 art"><button type="button" class="back" id="artv">← Todos los artículos</button><h1>${escN(A.titulo)}</h1><div class="sm">${fD(A.fecha+' 00:00')}</div>${A.bloques.map(bloqueArticulo).join('')}</article></div>`;
  $('#artv').onclick=()=>{st.art=null;renderAr();scrollTo({top:0,behavior:'instant'})};
  el.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>openSession(b.dataset.d));return}
 st.art=null;const lista=VISTAS.articulos;
 el.innerHTML=`<div class="grid"><div class="card c12"><h2>Artículos</h2>${lista.length?lista.map(a=>`<button type="button" class="artl" data-a="${escN(a.id)}"><b>${escN(a.titulo)}</b><span>${escN(a.resumen)}</span><small>${fD(a.fecha+' 00:00')} · Leer →</small></button>`).join(''):'<div class="empty">Todavía no hay artículos. Pídele a Claude que escriba uno.</div>'}</div></div>`;
 el.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{st.art=b.dataset.a;renderAr();scrollTo({top:0,behavior:'instant'})})}
