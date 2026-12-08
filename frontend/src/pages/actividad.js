/* ---------- ENTRENAMIENTOS ---------- */
/*__ACTIVIDAD_JS__*/
/*__COMPARAR_JS__*/
function renderLs(){
 st.lsn=20;// lista de 20 en 20 (spec 0029): vuelve a 20 al cambiar periodo, tipo o pestaña
 // Cálculos en ui/actividad.js (spec 0034), los mismos que recibe la app nativa; aquí solo se pinta
 const R0=filt(),TT=totalesActividades(R0),runs={length:TT.carreras};
 const km=TT.km,hs=TT.horas,cal=TT.kcal,rk=TT.rk,rt=TT.rt,days=TT.dias;
 const K=(b,l,s='')=>`<div class="card kpi c3"><b>${b}</b><span>${l}</span>${s?`<br><small>${s}</small>`:''}</div>`;
 $('#ls').innerHTML=`<div class="grid">`+K(R0.length,'Entrenamientos',days+' días activos')+K(fN(km,0)+' km','Distancia total')+K(fN(hs,1)+' h','Tiempo total',Math.round(cal).toLocaleString('es')+' kcal')+K(rk?fP(rk/rt)+' /km':'–','Ritmo medio carrera',runs.length+' carreras')+
  `<div class="card c8"><h2>Volumen semanal <span class="seg" id="met"><button data-m="km" class="${st.met=='km'?'on':''}">km</button><button data-m="h" class="${st.met=='h'?'on':''}">horas</button><button data-m="n" class="${st.met=='n'?'on':''}">sesiones</button></span></h2><div id="g1"></div></div>`+
  `<div class="card c4"><h2>Por tipo (tiempo)</h2><div id="g2"></div></div>`+
  `<div class="card c12"><h2>Calendario de actividad</h2><div id="g3"></div></div></div>`+
  `<div class="tools"><input id="q" placeholder="Buscar por nombre, tipo o lugar…" value="${st.q}"><select id="so"><option value="date">Más recientes</option><option value="dist">Mayor distancia</option><option value="dur">Mayor duración</option><option value="cal">Más calorías</option></select><button class="btn cmpb${st.cmp?' sec':''}" id="cmpb">${st.cmp?'Salir de comparar':'Comparar entrenamientos'}</button></div><div class="list" id="lst"></div><div id="lsm" style="text-align:center;margin:16px 0"></div><div id="cmpbar"></div>`;
 const list=()=>{let L=ordenarActividades(buscarActividades(R0,st.q,t=>ti(t)[0]),st.sort);
  cmpBarra(L);const sel=st.cmp?cmpSel():[];
  const resto=L.length-st.lsn;L=L.slice(0,st.lsn);
  $('#lsm').innerHTML=resto>0?`<button class="btn" id="lsmb">Ver ${Math.min(20,resto)} más (quedan ${resto})</button>`:'';
  if(resto>0)$('#lsmb').onclick=()=>{st.lsn+=20;list()};
  $('#lst').innerHTML=L.map(r=>{const t=ti(r.type),run=RUN(r.type);
  const cs=st.cmp?(sel.some(x=>x.activityId===r.activityId)?' sel':sel.length&&sel[0].type!==r.type?' off':''):'';
  return `<div class="act${st.cmp?' cmp':''}${cs}" onclick="tocaAct(${r.activityId})"${st.cmp?` role="checkbox" aria-checked="${cs===' sel'}"`:''}><div class="ic" style="background:${t[2]}22">${t[1]}</div><div style="min-width:0"><div class="n">${r.activityName||t[0]}</div><div class="s">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)} · ${t[0]}</div></div><div class="m">${r.distance>0?`<div><b>${fN((r.distance/1000),2)}</b><span>km</span></div>`:''}<div><b>${fT(r.duration)}</b><span>tiempo</span></div>${run?`<div><b>${fP(r.averageSpeed)}</b><span>/km</span></div>`:''}${r.averageHR?`<div><b>${Math.round(r.averageHR)}</b><span>bpm</span></div>`:''}</div></div>`}).join('')||'<div class="empty">Nada que mostrar</div>'};
 list();
 $('#cmpb').onclick=()=>{st.cmp=st.cmp?null:{sel:[],aviso:null};renderLs()};  // spec 0081
 $('#so').value=st.sort;$('#so').onchange=e=>{st.sort=e.target.value;st.lsn=20;list()};
 $('#q').oninput=e=>{st.q=e.target.value;st.lsn=20;list()};
 // semanal
 const W=volumenSemanalAct(R0,st.met);
 const wf={km:v=>fR(Math.round(v*10)/10)+' km',h:v=>fR(Math.round(v*10)/10)+' h',n:v=>Math.round(v)};
 bars($('#g1'),W.map(([k,v])=>[k,v,k.slice(5).split('-').reverse().join('/'),'Semana del '+fD(k+' 00:00')]),{fmt:wf[st.met]});
 document.querySelectorAll('#met button').forEach(b=>b.onclick=()=>{st.met=b.dataset.m;renderLs()});
 // tipos
 $('#g2').innerHTML=porTipoAct(R0).map(({tipo:t,seg:v,pct})=>`<div style="margin:7px 0"><div style="display:flex;justify-content:space-between"><span>${ti(t)[1]} ${ti(t)[0]}</span><span style="color:var(--mut)">${fN((v/3600),1)} h · ${Math.round(pct)}%</span></div><div style="height:7px;border-radius:4px;background:var(--bd);margin-top:3px"><div style="height:7px;border-radius:4px;width:${pct}%;background:${ti(t)[2]}"></div></div></div>`).join('')||'<div class="empty">Sin datos</div>';
 // calendario
 const CA=calendarioAct(R0,st.range),mp=CA.minutos,end=new Date(),a0=CA.desde;
 const nw=Math.ceil((end-a0)/(7*864e5))+1,cs=Math.min(16,Math.floor(1080/nw)),gp=3;let s=`<svg viewBox="0 0 ${nw*(cs+gp)+24} ${7*(cs+gp)+16}">`;
 ['L','','X','','V','','D'].forEach((l,i)=>s+=`<text x="0" y="${i*(cs+gp)+cs-3}">${l}</text>`);
 for(let w=0;w<nw;w++)for(let d=0;d<7;d++){const x=new Date(a0);x.setDate(x.getDate()+w*7+d);if(x>end)continue;const k=iso(x),m=mp[k]||0;
  const o=opacidadCal(m);s+=`<rect data-k="${k}" data-m="${Math.round(m)}" x="${24+w*(cs+gp)}" y="${d*(cs+gp)}" width="${cs}" height="${cs}" rx="3" fill="${m?'var(--ac)':'var(--bd)'}" opacity="${m?o:.5}"/>`}
 $('#g3').innerHTML=s+'</svg>';
 $('#g3').querySelectorAll('rect').forEach(r=>{r.onmousemove=e=>tipOn(e,`<b>${fD(r.dataset.k+' 00:00')}</b><br>${r.dataset.m>0?r.dataset.m+' min de actividad':'Descanso'}`);r.onmouseleave=tipOff;
  if(+r.dataset.m)r.onclick=()=>{const f=D.find(x=>dayKey(x.startTimeLocal)==r.dataset.k);f&&openAct(f.activityId)}});
}

