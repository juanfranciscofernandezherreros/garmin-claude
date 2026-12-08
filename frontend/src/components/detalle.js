/* ---------- DETALLE ---------- */
function openAct(id){
 const r=D.find(x=>x.activityId==id),d=X[id]||{},run=RUN(r.type),t=ti(r.type);
 // qué datos se enseñan: kpisActividad() de ui/actividad.js (spec 0034)
 const KF={dist:v=>[fN((v/1000),2)+' km','Distancia'],tiempo:v=>[fT(v),'Tiempo'],ritmo:v=>[fP(v)+' /km','Ritmo medio'],fc:v=>[Math.round(v[0])+' / '+Math.round(v[1]),'FC media / máx'],kcal:v=>[Math.round(v),'Kcal'],
  desnivel:v=>[Math.round(v)+' m','Desnivel +'],efecto:v=>[fN(v,1),'Efecto aeróbico'],carga:v=>[Math.round(v),'Carga'],vo2:v=>[v,'VO2 max'],
  zancada:v=>[fN(v/100,2)+' m','Longitud de zancada'],contacto:v=>[Math.round(v)+' ms','Contacto con el suelo'],oscilacion:v=>[fN(v,1)+' cm','Oscilación vertical'],relacion:v=>[fN(v,1)+' %','Relación vertical']};
 const kp=kpisActividad(r).map(([k,v])=>KF[k](v));
 let h=`<button class="back" onclick="closeAct()">← Volver</button><div style="display:flex;gap:12px;align-items:center;margin:14px 0 2px"><div class="ic" style="background:${t[2]}22">${t[1]}</div><div><h1 style="font-size:20px">${r.activityName||t[0]}</h1><div style="color:var(--mut)">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)} · ${t[0]}${r.locationName?' · '+r.locationName:''}${d.wx?` · ${d.wx[0]}°C, ${d.wx[1]}% hum., viento ${d.wx[2]}`:''}</div></div></div>`;
 h+=`<div class="kp">${kp.map(x=>`<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>`;
 if(d.zones?.length){const tot=d.zones.reduce((a,z)=>a+z[1],0)||1,cs=['#94a3b8','#3b82f6','#22c55e','#f59e0b','#ef4444'];
  h+=`<div class="card" style="margin-bottom:12px"><h2>Zonas de frecuencia cardíaca</h2><div class="zb">${d.zones.map(z=>`<i style="width:${z[1]/tot*100}%;background:${cs[z[0]-1]}"></i>`).join('')}</div><div class="zl">${d.zones.map(z=>`<span><span style="color:${cs[z[0]-1]}">●</span> Z${z[0]} · ${fT(z[1])} (${Math.round(z[1]/tot*100)}%)</span>`).join('')}</div></div>`}
 const s=d.s;if(s?.t){h+='<div class="card" style="margin-bottom:12px"><h2>Evolución</h2>';const ids=[];
  const add=(k,title)=>{ids.push([k,title]);h+=`<div style="color:var(--mut);font-size:12px;margin-top:6px">${title}</div><div id="dg_${k}"></div>`};
  if(s.hr)add('hr','Frecuencia cardíaca');if(s.sp&&run)add('sp','Ritmo (min/km)');if(s.el)add('el','Altitud (m)');if(s.cad&&run)add('cad','Cadencia');if(s.pw&&run)add('pw','Potencia (W)');
  h+='</div>';$('#drc').innerHTML=h;
  const xf=v=>fT(v),cfg={hr:['#ef4444',v=>Math.round(v)+' bpm','FC'],sp:['#f97316',v=>fP(v),'Ritmo'],el:['#16a34a',v=>Math.round(v)+' m','Altitud'],cad:['#8b5cf6',v=>Math.round(v)+' ppm','Cadencia'],pw:['#0891b2',v=>Math.round(v)+' W','Potencia']};
  ids.forEach(([k])=>{let y=s[k];if(k==='sp')y=ritmoDetalle(y);line($('#dg_'+k),s.t,[{y,color:cfg[k][0],fmt:cfg[k][1],label:cfg[k][2]}],{h:120,xfmt:xf,invert:false})})}
 else $('#drc').innerHTML=h;
 let h2='';
 if(d.laps?.length>1&&r.distance>0){const mx=Math.max(...d.laps.map(l=>l[4]||0)),mn=Math.min(...d.laps.filter(l=>l[4]>0.5).map(l=>l[4]));
  h2+=`<div class="card" style="margin-bottom:12px"><h2>Vueltas</h2><div class="tw"><table><thead><tr><th>#</th><th>Km</th><th>Tiempo</th><th>Ritmo</th><th>FC</th><th>Máx</th><th>Desn+</th><th>Cad</th><th>W</th></tr></thead><tbody>${d.laps.map((l,i)=>`<tr><td>${i+1}</td><td>${fN((l[0]/1000),2)}</td><td>${fT(l[1])}</td><td>${fP(l[4])}<span class="pb" style="width:${l[4]>0.5?20+60*(l[4]-mn)/((mx-mn)||1):0}px"></span></td><td>${l[2]??'–'}</td><td>${l[3]??'–'}</td><td>${l[5]??'–'}</td><td>${l[6]||'–'}</td><td>${l[7]||'–'}</td></tr>`).join('')}</tbody></table></div></div>`}
 if(d.sets?.length){h2+=`<div class="card"><h2>Series</h2><div class="tw"><table><thead><tr><th>#</th><th>Ejercicio</th><th>Reps</th><th>Peso</th><th>Tiempo</th></tr></thead><tbody>${d.sets.map((x,i)=>`<tr><td>${i+1}</td><td style="text-align:left">${(x[0]||'–').replace(/_/g,' ').toLowerCase()}</td><td>${x[1]??'–'}</td><td>${x[2]?Math.round(x[2]/10)/100+' kg':'–'}</td><td>${fT(x[3])}</td></tr>`).join('')}</tbody></table></div></div>`}
 $('#drc').insertAdjacentHTML('beforeend',h2);
 $('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden'}
function closeAct(){$('#dr').style.display='none';document.body.style.overflow='';tipOff();
 if(st.cmpAbierta){st.cmpAbierta=false;if(st.cmp){st.cmp.sel=[];st.cmp.aviso=null}renderLs()}}  // al volver de una comparación (spec 0081)

