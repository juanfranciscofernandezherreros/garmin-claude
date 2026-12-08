/* ---------- AGENDA: resumen de cada día (plan, lo hecho, recuperación y valoración) ---------- */
/*__AGENDA_JS__*/
function renderAg(){
 // Cálculos en ui/agenda.js (spec 0034), los mismos que recibe la app nativa; aquí solo se pinta
 const G=agendaDatos(st.agn||30),{M,today,fut}=G;
 const franja=fut.length?`<div class="card agf"><div class="agft">Próximos días</div>`+fut.map(k=>{const p=M[k],dl=diaCorto(k);
  return `<div class="agfl" onclick="openSession('${k}')"><b>${dl}</b><span>${ICO[p.t]||'😴'} ${p.label}${p.km?' · '+p.km+' km':''}</span></div>`}).join('')+`</div>`:'';
 // semanas plegables (spec 0029): la actual y la anterior abiertas, las más antiguas plegadas
 let h='',cw='',wi=0;
 G.dias.forEach(({k,p,a,h:hh,s,R})=>{
  const w=wkOf(k);if(w!==cw){cw=w;const [ak,pk]=agendaSemana(w,M),e=new Date(w+'T00:00');e.setDate(e.getDate()+6);
   h+=(wi?'</details>':'')+`<details class="agwk"${wi<2?' open':''}><summary class="agw"><span>Semana del ${fD(w+' 00:00')} al ${fD(iso(e)+' 00:00')}</span><span>🏃 ${fN(ak,1)}${pk?' de '+Math.round(pk):''} km</span></summary>`;wi++}
  const dl=diaLargo(k);
  h+=`<div class="card ag" style="border-left:4px solid ${R.c}${k>today?';opacity:.75':''}"><div class="agh"><div>`+
   `<b>${dl}</b>${k===today?' <span class="agv" style="background:var(--ac);color:#fff;padding:1px 8px">Hoy</span>':''}`+
   `<div class="sm${p?' pl':''}"${p?` onclick="openSession('${k}')"`:''}>${p?`${ICO[p.t]||'😴'} Plan: ${p.label}${p.km?' · '+p.km+' km':''}`:'Fuera del plan'}</div></div>`+
   `<span class="agv" style="color:${R.c};background:color-mix(in srgb,${R.c} 12%,transparent)">${R.v}</span></div>`+
   a.map(r=>`<div class="aga" onclick="openAct(${r.activityId})">${lineaActividad(r)} →</div>`).join('')+
   ((hh||s)&&k<=today?`<div class="agr">`+saludDia(hh,s).map(([x,b,y])=>`<span>${x}<b>${b}</b>${y}</span>`).join('')+`</div>`:'')+
   (R.txt?`<p class="agn">${R.txt}</p>`:'')+`</div>`+(k===today?franja:'')});
 h+=wi?'</details>':'';
 h+=G.mas?`<div style="text-align:center;margin:16px 0"><button class="btn" id="agm">Ver 30 días más</button></div>`:'';
 const n=st.agn||30;$('#ag').innerHTML=h;const b=$('#agm');if(b)b.onclick=()=>{st.agn=n+30;renderAg()}}
