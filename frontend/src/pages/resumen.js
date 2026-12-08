/* ---------- RESUMEN ---------- */
/* ---------- portada: hoy, próxima carrera, semana ---------- */
const pasosSesion=(S,col)=>S.map((s,i)=>`<div style="display:flex;gap:12px;padding:9px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:120px;color:${col}">${s[0]}</b><span>${s[1]}</span></div>`).join('');
function hero(ver=''){
 const today=iso(new Date()),M=dayPlan(),T0=tarjetaHoy(today,M),dia=T0.fecha,p=M[dia];
 const nx=PL.races.find(r=>r.fecha>=today);
 const d0=new Date(today+'T00:00');d0.setDate(d0.getDate()-((d0.getDay()+6)%7));
 const pk=kmPlanSemana(iso(d0),M);let ak=0;for(let i=0;i<7;i++){const x=new Date(d0);x.setDate(x.getDate()+i);const k=iso(x);
  D.forEach(r=>{if(RUN(r.type)&&dayKey(r.startTimeLocal)===k)ak+=r.distance/1000})}
 const days=nx?Math.round((new Date(nx.fecha+'T00:00')-new Date(today+'T00:00'))/864e5):0;
 const last=D[0];
 // pasos de la misma sesión que enseña la tarjeta Hoy, con steps() como la ficha del día (spec 0052)
 const wk=p&&PL.weeks.find(x=>x.n===p.w),pasos=p?steps(p,wk,dia,M):[];
 const que=pasos.length?`<div class="card h-que" style="border-left:4px solid ${COL[p.t]}"><h2>Qué hacer</h2><div class="sm">${T0.hecho?'Mañana':'Hoy'} · ${p.label}</div><div>${pasosSesion(pasos,COL[p.t])}</div></div>`:'';
 // comida de hoy (spec 0053): siempre la de hoy, aunque la tarjeta de la sesión ya enseñe mañana. Datos de ui/nutricion.js
 const C=comidaDeHoy(today,M);
 const com=C?`<div class="card h-com" style="border-left:4px solid ${C.col}"><h2>Qué comer hoy</h2><div class="sm">${C.tipo}</div><div class="kp" style="margin:0">${C.kp.map(([b,t])=>`<div><b>${b}</b><span>${t}</span></div>`).join('')}</div>`+
  (C.sinDeficit?`<div class="sm">➕ ${C.sinDeficit}</div>`:'')+`<div>${pasosSesion(C.menu,C.col)}</div><div class="sm">${C.aviso}</div>`+
  `<a href="#" style="color:var(--ac)" onclick="irA('nu');return false">Ver Nutrición</a></div>`:'';
 return `<div class="hero">`+
  `<div class="card h-hoy" style="border-left:4px solid ${p?COL[p.t]:'var(--bd)'}"><h2>${T0.hecho?'Mañana':'Hoy'} · ${fD(dia+' 00:00')}</h2>${p?`<div class="row"><div class="ic" style="background:${COL[p.t]}22">${ICO[p.t]||'😴'}</div><div><div class="big">${p.label}</div><div class="sm">${p.km?p.km+' km · ':''}${(nutDay(dia,p)||{}).kcal||''} kcal</div></div></div><button class="btn" onclick="openSession('${dia}')">Ver sesión</button>`:'<div class="big">Fuera del plan</div>'}${T0.hecho?`<div class="sm">✓ Hoy hecho:${hechasDelDia(today).map(r=>`<div style="margin-top:4px"><a href="#" style="color:var(--ac)" onclick="openAct(${r.activityId});return false">${escN(textoHecha(r))}</a></div>`).join('')}<div style="margin-top:8px"><a href="#" style="color:var(--mut)" onclick="openSession('${today}');return false">Ver el plan de hoy</a></div></div>`:''}</div>`+ver+que+com+
  `<div class="card h-car"><h2>Próxima carrera</h2>${nx?`<div class="big">${nx.nombre}</div><div class="sm">${nx.distancia} · ${fD(nx.fecha+' 00:00')}${nx.provisional?' · fecha provisional':''}</div><div class="dias">${days===0?'¡Hoy!':days+' días'}</div>`:'<div class="sm">Sin carreras próximas</div>'}</div>`+
  `<div class="card h-sem"><h2>Esta semana</h2><div class="big">${fN(ak,1)} <span class="sm">de ${Math.round(pk)} km</span></div><div class="bar"><i style="width:${pk?Math.min(100,ak/pk*100):0}%"></i></div><div class="sm" style="margin-top:auto">Última actividad: <a href="#" style="color:var(--ac)" onclick="openAct(${last.activityId});return false">${last.activityName||ti(last.type)[0]}</a> · ${fD(last.startTimeLocal)}</div></div>`+
 `</div>`}
/* ---------- umbral de lactato ---------- */
// PL.lt: {fecha, velocidad (m/s), fc, potencia (W)} (spec 0015). LTS: [nombre, clave, color, nº del contenedor #ltN]
/*__FORMA_JS__*/
function ltCard(){
 // Cálculo en ui/forma.js (spec 0034), el mismo que recibe la app nativa; aquí solo se pinta
 const U=umbralDatos();if(!U)return '';
 const fd=d=>new Date(d+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
 const wt=U.peso;
 const kpi=K=>{const {nombre:n,color:c,i}=K,a=K.ultimo;
  const val=i===1?fP(a.velocidad)+' <small>/km</small>':i===2?a.fc+' <small>ppm</small>':a.potencia+' <small>W</small>';
  const good=v=>K.mejor==='menos'?v<0:K.mejor==='mas'?v>0:null;
  const ch=(v,txt)=>{if(!v)return `<span class="sm">= ${txt}</span>`;const g=good(v),u=i===1?' s/km':i===2?' ppm':' W';
   return `<span style="color:${g==null?'var(--mut)':g?'var(--ok)':'var(--bad)'};font-weight:600">${v>0?'+':'−'}${Math.abs(v)}${u}</span> <span class="sm">${txt}</span>`};
  return `<div class="card c4" style="border-top:3px solid ${c}"><h2>${n} en umbral</h2><div style="font-size:30px;font-weight:700;letter-spacing:-.02em">${val}</div>`+
   (i===3&&wt?`<div class="sm">${fN((a.potencia/wt),2)} W/kg con ${fR(wt)} kg</div>`:'')+
   `<div style="margin-top:6px">${K.anterior?ch(K.anterior.v,'desde el '+fd(K.anterior.fecha)):''}</div><div>${K.inicio?ch(K.inicio.v,'desde el '+fd(K.inicio.fecha)):''}</div>`+
   `<div id="lt${i}" style="margin-top:8px"></div></div>`};
 return `<div class="grid"><div class="card c12" style="border-left:4px solid #f97316;padding-bottom:10px"><h2>Umbral de lactato <small style="text-transform:none;letter-spacing:0">· estimación de Garmin · última actualización ${fd(U.fecha)} · ${U.mediciones} mediciones</small></h2>`+
  `<div class="sm">Ritmo, pulso y potencia que puedes mantener ~1 h. Garmin lo recalcula tras carreras exigentes; si el ritmo baja con la misma FC, estás mejorando.</div></div>`+
  U.kpis.map(kpi).join('')+`</div>`}

function ltCharts(){
 const xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'}),fm=v=>Math.floor(v)+':'+pad(Math.round(v%1*60)%60);
 const U=umbralDatos();if(!U)return;
 U.kpis.forEach(({nombre:n,color:c,i,serie:P})=>{const el=$('#lt'+i);if(!el)return;
  line(el,P.map(r=>+new Date(r.fecha+'T00:00')),[{y:P.map(r=>r.y),color:c,label:n,
   fmt:i===1?v=>fm(v)+' /km':i===2?v=>Math.round(v)+' ppm':v=>Math.round(v)+' W'}],{W:Math.max(260,el.clientWidth||320),h:140,invert:i===1,xfmt:xf,dots:true})})}
let ltRz;addEventListener('resize',()=>{clearTimeout(ltRz);ltRz=setTimeout(ltCharts,150)});
/* ---------- pasos y calorías ---------- */
function daily(){
 const P=pasosDatos();if(!P)return '';
 const nf=v=>v.toLocaleString('es-ES');
 return `<div class="grid"><div class="card c12"><h2>Pasos y calorías · ${fD(P.fecha+' 00:00')}</h2>
  <div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:28px">${nf(P.pasos)}</b><span class="sm">pasos de ${nf(P.objetivo)}</span></div>
  <div class="bar" style="margin:6px 0 14px"><i style="width:${P.pct}%;background:${P.pasos>=P.objetivo?'var(--ok)':'var(--ac)'}"></i></div>
  <div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:28px">${nf(P.kcal)}</b><span class="sm">${P.textoKcal}</span></div>
  <div class="sm">${nf(P.kcal_activas)} activas + ${nf(P.kcal-P.kcal_activas)} en reposo${P.enCurso?' · '+P.enCurso:''}</div>
  <div class="kp" style="margin-bottom:0"><div><b>${nf(P.pasos7)}</b><span>pasos/día · 7 días</span></div><div><b>${nf(P.kcal7)}</b><span>kcal/día · 7 días</span></div><div><b>${P.diasObjetivo}/${P.dias}</b><span>días con objetivo (30 d)</span></div></div></div>
</div>`}
// pasos y calorías de los últimos 30 días: en Forma (spec 0030)
function dailyHist(){if(!(PL.stats||[]).length)return '';
 return `<div class="grid"><div class="card c12"><h2>Pasos y calorías · 30 días <span class="seg" id="dm"><button data-m="0" class="${!st.dm?'on':''}">tabla</button><button data-m="1" class="${st.dm===1?'on':''}">gráfica pasos</button><button data-m="3" class="${st.dm===3?'on':''}">gráfica calorías</button></span></h2><div id="dg"></div></div></div>`}
function dailyTable(el){
 const S=(PL.stats||[]).slice(-30).reverse(),nf=v=>v.toLocaleString('es-ES'),A={};
 D.forEach(r=>{const k=dayKey(r.startTimeLocal);(A[k]=A[k]||[]).push(ti(r.type)[1])});
 el.innerHTML=`<div class="tw" style="max-height:420px"><table><thead><tr><th>Fecha</th><th>Pasos</th><th>Objetivo</th><th style="text-align:left;min-width:90px">%</th><th>Kcal totales</th><th>Activas</th><th>Reposo</th><th style="text-align:left">Actividad</th></tr></thead><tbody>${S.map(r=>{const p=Math.round(r.pasos/r.objetivo*100),ok=r.pasos>=r.objetivo;
  return `<tr><td>${new Date(r.fecha+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric',month:'short'})}</td><td><b>${nf(r.pasos)}</b></td><td>${nf(r.objetivo)}</td><td style="text-align:left"><span style="display:inline-block;width:50px;height:6px;border-radius:3px;background:var(--bd);vertical-align:middle;margin-right:6px"><i style="display:block;height:6px;border-radius:3px;width:${Math.min(100,p)}%;background:${ok?'var(--ok)':'var(--neutral)'}"></i></span>${p}%</td><td><b>${nf(r.kcal)}</b></td><td>${nf(r.kcal_activas)}</td><td>${nf(r.kcal-r.kcal_activas)}</td><td style="text-align:left">${(A[r.fecha]||[]).join(' ')}</td></tr>`}).join('')}</tbody></table></div>`}
function dailyChart(){const el=$('#dg');if(!el)return;
 document.querySelectorAll('#dm button').forEach(b=>b.onclick=()=>{st.dm=+b.dataset.m;document.querySelectorAll('#dm button').forEach(x=>x.classList.toggle('on',x===b));dailyChart()});
 if(!st.dm)return dailyTable(el);
 const S=(PL.stats||[]).slice(-30),m=st.dm===3?'kcal':'pasos';
 bars(el,S.map(r=>[r.fecha,r[m],r.fecha.slice(8)+'/'+r.fecha.slice(5,7),fD(r.fecha+' 00:00')+(m==='pasos'?` · objetivo ${r.objetivo.toLocaleString('es-ES')}`:` · ${r.kcal_activas} activas`)]),{fmt:v=>Math.round(v).toLocaleString('es-ES')+(m==='pasos'?' pasos':' kcal'),colors:S.map(r=>m==='pasos'?(r.pasos>=r.objetivo?'var(--ok)':'var(--neutral)'):'#f97316')})}
/* ---------- RESUMEN: entrenador personal (datos de coach.py) ---------- */
/*__RESUMEN_JS__*/
function renderRs(){const C=PL.coach;
 if(!C){$('#rs').innerHTML='<div class="card" style="margin-top:16px"><div class="empty">No hay resumen disponible.</div></div>';return}
 const li=(a,emp)=>a.length?`<div class="cl">${a.map(x=>`<div><div class="e">${x[0]}</div><div><b>${x[1]}</b><span>${x[2]}</span></div></div>`).join('')}</div>`:`<div class="sm">${emp}</div>`;
 $('#rs').innerHTML=`<div class="grid">`+
  `<div class="card c12" style="border-left:4px solid ${C.verdict[0]}"><h2>Tu entrenador · análisis del ${fD(C.date+' 00:00')}</h2><div class="cv"><i style="background:${C.verdict[0]}"></i><b>${C.verdict[1]}</b></div>${(()=>{const F=C.msg_partes||[C.msg],li=x=>`<li>${x}</li>`;// frases del entrenador en lista (spec 0030)
   return `<ul class="cmsg">${F.slice(0,3).map(li).join('')}</ul>`+(F.length>3?`<details class="cmas"><summary>Ver análisis completo</summary><ul class="cmsg">${F.slice(3).map(li).join('')}</ul></details>`:'')})()}</div>`+
  `<div class="card c12"><h2>Números clave</h2><div class="ckp">${C.kpi.map(k=>`<div><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div></div>`+
  `<div class="card c7"><h2>Prioridades de esta semana</h2>${li(C.actions,'Sin plan para esta semana.')}</div>`+
  `<div class="card c5"><h2>Volumen semanal · real vs plan</h2><div id="cvol"></div><div class="sm" style="margin-top:6px"><span style="color:var(--ac)">■</span> real · <span style="color:#94a3b8">■</span> plan · <span style="color:#cbd5e1">■</span> semana en curso (plan)</div></div>`+
  `<div class="card c6 cg2"><h2><span><b>✓</b> Lo que va bien</span></h2>${li(C.good,'Aún no hay suficientes datos.')}</div>`+
  `<div class="card c6 cw2"><h2><span><b>!</b> A vigilar</span></h2>${li(C.watch,'Nada importante que corregir. ¡Sigue así!')}</div>`+
  (C.info.length?`<div class="card c12"><h2>Notas</h2>${li(C.info,'')}</div>`:'')+
  `</div><div class="sm" style="margin-top:12px">Orientación automática a partir de tus datos de Garmin y del plan. No sustituye a un entrenador ni a un médico.</div>`;
 // semana en curso: barra del plan en gris claro hasta que lo hecho la supere (volBarras() en ui/resumen.js, spec 0034)
 const VB=volBarras(C.vol),VC={curso:'#cbd5e1',real:'var(--ac)',plan:'#94a3b8'};
 bars($('#cvol'),VB.map(v=>[v.lunes,v.valor,v.lunes.slice(8)+'/'+v.lunes.slice(5,7),'Semana del '+fD(v.lunes+' 00:00')+(v.real!=null?` · hecho ${v.real} km`:'')+(v.plan!=null?` · plan ${v.plan} km`:'')]),
  {fmt:v=>Math.round(v)+' km',h:170,colors:VB.map(v=>VC[v.tipo])})}
