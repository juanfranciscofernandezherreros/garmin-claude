/* ---------- control ---------- */
/* ---------- PLAN ---------- */
let PL=JSON.parse(pj.textContent);
// Cumplimiento semanal: km previstos frente a hechos, sesión clave, larga, carrera y sesiones del plan hechas
function compliance(today){
 // Cálculo en ui/plan.js (spec 0034), el mismo que recibe la app nativa; aquí solo se pinta
 const ok='<span style="color:var(--ok);font-weight:600">✓</span>',ko='<span style="color:var(--bad);font-weight:600">✗</span>',na='<span class="sm">–</span>';
 const rows=cumplimientoDatos(today).map(F=>{const {live,ak,pk,pct}=F,col='var(--'+F.col+')';
  const q=F.q==null?null:F.q?ok:ko;
  const l=F.l==null?null:F.l.estado==='ok'?ok+` <span class="sm">${fN(F.l.mx,1)}/${F.l.km} km</span>`:F.l.estado==='warn'?`<span style="color:var(--warn)">${fN(F.l.mx,1)}/${F.l.km} km</span>`:ko;
  const rc=F.rc==null?null:F.rc.ok?ok+` <span class="sm">${fT(F.rc.dur)}</span>`:ko;
  return `<tr${live?' style="background:var(--bg)"':''}><td><b>${F.n}</b> <span class="sm">${fdS(F.lunes)}${live?' · en curso':''}</span></td><td style="text-align:left">${F.fase}</td>`+
   `<td style="text-align:left"><span style="display:inline-block;width:60px;height:6px;border-radius:3px;background:var(--bd);vertical-align:middle;margin-right:6px"><i style="display:block;height:6px;border-radius:3px;width:${Math.min(100,pct)}%;background:${col}"></i></span>${fN(ak,1)} / ${pk} km <span class="sm">(${pct}%)</span></td>`+
   `<td>${q??na}</td><td>${l??na}</td><td>${rc??na}</td><td>${F.plan?`${F.done}/${F.plan}`:'–'}</td></tr>`}).join('');
 return `<div class="card c12"><h2>Cumplimiento del plan</h2>${rows?`<div class="tw" style="max-height:none"><table><thead><tr><th>Semana</th><th style="text-align:left">Fase</th><th style="text-align:left">Km de carrera (hecho / previsto)</th><th>Sesión clave</th><th>Larga</th><th>Carrera</th><th>Días con entreno</th></tr></thead><tbody>${rows}</tbody></table></div><div class="sm" style="margin-top:8px">Sesión clave = el miércoles se corrió. Larga ✓ si llegaste al 85 % de lo previsto. «Días con entreno» cuenta los días del plan (sin descansos ni libres) en los que hubo actividad.</div>`:'<div class="empty">El plan aún no ha empezado</div>'}</div>`}
function renderPl(){
 const today=iso(new Date());
 if(!st.pm){const t=today.slice(0,7),[m0,m1]=MESES_PLAN;st.pm=t<m0?m0:t>m1?m1:t}
 const dd=s=>Math.ceil((new Date(s+'T00:00')-new Date(today+'T00:00'))/864e5);
 const fdd=s=>new Date(s+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
 const half=PL.races.find(r=>r.nombre.startsWith('Media'));
 const up=PL.races.filter(r=>dd(r.fecha)>=0);
 let h=`<div class="grid"><div class="card c12" style="border-left:4px solid var(--ac)"><h2>Para qué es este plan</h2>
  <div style="font-size:16px;line-height:1.5;margin-bottom:12px">${OBJETIVO_PLAN}</div>
  <div style="display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">${FASES_PLAN.map((p,i)=>`<div style="background:var(--bg);border-radius:10px;padding:10px 12px"><div class="sm">Bloque ${i+1} · ${p[0]}</div><b>${p[1]}</b><div class="sm" style="margin-top:2px">${p[2]}</div></div>`).join('')}</div>
  ${(()=>{const SA=semanaActualPlan(today);if(!SA)return '';
   return `<div class="sm" style="margin-top:12px">Ahora estás en la <b>semana ${SA.n}</b>, fase <b>${SA.fase}</b> (bloque ${SA.bloque}), con <b>${SA.km} km</b> de carrera previstos:<br>${SA.dias.map(x=>`<b>${x.d}</b> ${x.label}${x.km?' ('+x.km+' km)':''}`).join(' · ')}</div>`})()}
  <div class="sm" style="margin-top:6px">${SEMANA_TIPO}</div></div>
  <div class="card kpi c4"><b>${Math.max(0,dd(half.fecha))} días</b><span>para la Media Maratón de Madrid</span><br><small>${fdd(half.fecha)}</small></div>`+
 `<div class="card c8"><h2>Próximas carreras</h2><div class="kp">${up.map(r=>`<div><b>${r.distancia}${r.provisional?' <small style="font-weight:400">(prov.)</small>':''}</b><span>${r.nombre}<br>${fdd(r.fecha)} · en ${dd(r.fecha)} días</span></div>`).join('')}</div></div>`+
 compliance(today)+
 `<div class="card c12" id="cal"></div>`+
 `<div class="card c12"><h2>Ritmos de referencia <small style="text-transform:none;letter-spacing:0">· ${TX.ritmos_nota}</small></h2><div class="kp">${TX.ritmos.map(x=>`<div><b>${x[1]}</b><span>${x[0]}</span></div>`).join('')}</div></div>`+
 `<div class="card c12"><h2>Claves del plan</h2><div style="display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">${TX.claves.map(x=>`<div style="background:var(--bg);border-radius:10px;padding:10px 12px"><b>${x[0]}</b><div class="sm" style="margin-top:4px">${x[1]}</div></div>`).join('')}</div></div>`+
 '</div>';$('#pl').innerHTML=h;renderCal()}

/*__PLAN_JS__*/
function openSession(k){
 const M=dayPlan(),p=M[k];if(!p)return;const wk=PL.weeks.find(x=>x.n===p.w),S=steps(p,wk,k,M);
 const a=D.filter(r=>dayKey(r.startTimeLocal)===k);
 const col=COL[p.t],ic=ICO[p.t]||'😴';
 let h=`<button class="back" onclick="closeAct()">← Volver</button><div style="display:flex;gap:12px;align-items:center;margin:14px 0"><div class="ic" style="background:${col}22">${ic}</div><div><h1 style="font-size:20px">${p.label}</h1><div style="color:var(--mut)">${fD(k+' 00:00')}${p.km?' · '+p.km+' km':''} · Semana ${wk.n} · ${subtituloFase(k,wk)}${wkTag(wk)}</div></div></div>`;
 h+=`<div class="card"><h2>Qué hacer</h2>${pasosSesion(S,col)}</div>`;
 if(kmAKm(p))h+=`<div class="card" style="margin-top:12px"><h2>Km a km (objetivo 55:53 · cotas oficiales: salida 718 m, meta 574 m)</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Km</th><th>Ritmo</th><th>Acumulado</th><th style="text-align:left">Tramo</th></tr></thead><tbody>${TX.zara_km.map((z,i)=>`<tr><td>${i+1}</td><td>${z[0]}</td><td>${z[1]}</td><td style="text-align:left;white-space:normal">${z[2]}</td></tr>`).join('')}</tbody></table></div></div>`;
 const nd=nutDay(k,p);if(nd)h+=`<div class="card" style="margin-top:12px;border-left:4px solid ${nd.col}"><h2>Alimentación</h2>Día <b>${nd.name.toLowerCase()}</b> · ${nd.kcal} kcal · carbohidratos ${nd.hc} · proteína ~140 g${nd.why?` <span class="sm">(sin déficit: ${nd.why})</span>`:''}</div>`;
 h+=a.length?`<div class="card" style="margin-top:12px"><h2>Hecho ✓</h2>${a.map(r=>`<div style="cursor:pointer;color:var(--ac);padding:4px 0" onclick="openAct(${r.activityId})">${ti(r.type)[1]} ${r.activityName||ti(r.type)[0]} · ${r.distance>0?fN((r.distance/1000),2)+' km · ':''}${fT(r.duration)} →</div>`).join('')}</div>`:'';
 $('#drc').innerHTML=h;$('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden'}

/* ---------- calendario mensual ---------- */
function renderCal(){
 const M=dayPlan(),el=$('#cal'),[Y,Mo]=st.pm.split('-').map(Number),first=new Date(Y,Mo-1,1),last=new Date(Y,Mo,0),today=iso(new Date());
 const start=new Date(first);start.setDate(1-((first.getDay()+6)%7));
 const act=carrerasPorDia();  // ui/plan.js
 const I=ICO,C=COL;
 let h=`<h2><span>Calendario · ${first.toLocaleDateString('es',{month:'long',year:'numeric'})}</span><span><button class="back" id="pm0">←</button> <button class="back" id="pm1">→</button></span></h2><div class="cg">`+['Lun','Mar','Mié','Jue','Vie','Sáb','Dom','Semana'].map(x=>`<div class="ch">${x}</div>`).join('');
 for(let w=0;;w++){const ws=new Date(start);ws.setDate(ws.getDate()+7*w);if(ws>last)break;const pk=kmPlanSemana(iso(ws),M);let ak=0;
  for(let i=0;i<7;i++){const d=new Date(ws);d.setDate(d.getDate()+i);const k=iso(d),p=M[k],a=act[k],inM=d.getMonth()===Mo-1;
   if(a)ak+=a.reduce((x,r)=>x+r.distance/1000,0);
   h+=`<div class="cc${inM?'':' out'}${k===today?' td':''}${k===st.pd?' sel':''}${p&&p.t==='r'?' rc':''}${esClub(p)?' club':''}" data-k="${k}"><div class="dn">${d.getDate()}</div>`+
    (p&&p.t!=='rest'?`<div class="chip2"${esClub(p)?'><em class="clubt">CLUB</em>':` style="border-left:3px solid ${C[p.t]};background:${C[p.t]}1f">`}<span class="lb">${p.label}</span><b>${I[p.t]} ${p.km?p.km+' km':''}</b></div>`:'')+
    (a?`<div class="done">✓ ${fN(a.reduce((x,r)=>x+r.distance/1000,0),1)} km</div>`:'')+`</div>`}
  h+=pk?`<div class="cc sm2"><b>${Math.round(pk)} km</b><span>${ak?fN(ak,1)+' hechos':'plan'}</span></div>`:`<div class="cc sm2"><b>${ak?fN(ak,1):'–'}</b><span>${ak?'km hechos':''}</span></div>`}
 h+='</div>';const p=M[st.pd];
 h+=`<div class="sm" style="margin-top:8px">Pulsa un día para ver qué hacer · ⚡ calidad · 🏃 rodaje · 🛣️ larga · 🔥 funcional · 💪 funcional fuerza · 🧘 Pilates · 🚴 cycling · 🥾 libre · 🏋️ fuerza · 🏁 carrera · ✓ hecho · <span class="clubk">CLUB</span> en lila: entrenamiento con el club</div>`;
 el.innerHTML=h;
 const go=n=>{const x=new Date(Y,Mo-1+n,1),k=x.getFullYear()+'-'+pad(x.getMonth()+1);if(k>=MESES_PLAN[0]&&k<=MESES_PLAN[1]){st.pm=k;renderCal()}};
 $('#pm0').onclick=()=>go(-1);$('#pm1').onclick=()=>go(1);
 el.querySelectorAll('.cc[data-k]').forEach(c=>c.onclick=()=>{const k=c.dataset.k;if(M[k])openSession(k);else{const a=D.find(r=>dayKey(r.startTimeLocal)===k);a&&openAct(a.activityId)}})}

