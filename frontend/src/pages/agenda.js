/* ---------- AGENDA: resumen de cada día (plan, lo hecho, recuperación y valoración) ---------- */
function renderAg(){
 // Todos los días vienen calculados: aquí solo se enseñan de 30 en 30
 const G=VISTAS.agendaDias,today=iso(new Date()),n=st.agn||30;
 const franja=G.futuros.length?`<div class="card agf"><div class="agft">Próximos días</div>`+G.futuros.map(p=>
  `<div class="agfl" onclick="openSession('${p.fecha}')"><b>${p.dl}</b><span>${p.icono} ${p.label}${p.km?' · '+p.km+' km':''}</span></div>`).join('')+`</div>`:'';
 // semanas plegables (spec 0029): la actual y la anterior abiertas, las más antiguas plegadas
 let h='',cw='',wi=0;
 G.dias.slice(0,n).forEach(d=>{
  const k=d.fecha,p=d.plan;
  if(d.semana!==cw){cw=d.semana;const w=G.semanas[cw];
   h+=(wi?'</details>':'')+`<details class="agwk"${wi<2?' open':''}><summary class="agw"><span>${w.titulo}</span><span>${w.km}</span></summary>`;wi++}
  h+=`<div class="card ag" style="border-left:4px solid ${d.c}${k>today?';opacity:.75':''}"><div class="agh"><div>`+
   `<b>${d.dl}</b>${k===today?' <span class="agv" style="background:var(--ac);color:#fff;padding:1px 8px">Hoy</span>':''}`+
   `<div class="sm${p?' pl':''}"${p?` onclick="openSession('${k}')"`:''}>${p?`${p.icono} Plan: ${p.label}${p.km?' · '+p.km+' km':''}`:'Fuera del plan'}</div></div>`+
   `<span class="agv" style="color:${d.c};background:color-mix(in srgb,${d.c} 12%,transparent)">${d.v}</span></div>`+
   d.acts.map(a=>`<div class="aga" onclick="openAct(${a.id})">${a.texto} →</div>`).join('')+
   (d.salud.length?`<div class="agr">`+d.salud.map(([x,b,y])=>`<span>${x}<b>${b}</b>${y}</span>`).join('')+`</div>`:'')+
   (d.txt?`<p class="agn">${d.txt}</p>`:'')+`</div>`+(k===today?franja:'')});
 h+=wi?'</details>':'';
 h+=G.dias.length>n?`<div style="text-align:center;margin:16px 0"><button class="btn" id="agm">Ver 30 días más</button></div>`:'';
 $('#ag').innerHTML=h;const b=$('#agm');if(b)b.onclick=()=>{st.agn=n+30;renderAg()}}
