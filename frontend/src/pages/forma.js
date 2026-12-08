/* ---------- RENDIMIENTO ---------- */
const xfY=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
const fmM=v=>Math.floor(v)+':'+pad(Math.round(v%1*60)%60);
// punto más cercano a hace n días
function vo2Card(){
 const V=vo2Datos();if(!V)return '';
 const ch=(x,txt)=>{const d=x.d;return `<div><span style="color:${d>0?'var(--ok)':d<0?'var(--bad)':'var(--mut)'};font-weight:600">${d>0?'+':d<0?'−':'='}${d?fR(Math.abs(d)):''}</span> <span class="sm">${txt} (${fD(x.fecha+' 00:00')})</span></div>`};
 return `<div class="card c6" style="border-top:3px solid #0ea5e9"><h2>VO2 max · carrera</h2><div style="font-size:30px;font-weight:700">${fR(V.valor)}</div>${ch(V.tresMeses,'en 3 meses')}${ch(V.unAnyo,'en un año')}<div id="vo" style="margin-top:8px"></div></div>`}
function predCard(){
 const Pd=predDatos();if(!Pd)return '';
 const ch=d=>{if(d==null)return '–';return `<span style="color:${d<0?'var(--ok)':d>0?'var(--bad)':'var(--mut)'}">${d<0?'−':d>0?'+':''}${fT(Math.abs(d))}</span>`};
 return `<div class="card c6" style="border-top:3px solid #6366f1"><h2>Predicción de carrera · Garmin</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Distancia</th><th>Tiempo</th><th>Ritmo</th><th>vs 3 meses</th><th>vs 1 año</th></tr></thead><tbody>`+
  Pd.filas.map(F=>`<tr><td><b>${F.nombre}</b></td><td><b>${F.t?fT(F.t):'–'}</b></td><td>${F.t?fP(F.metros/F.t)+' /km':'–'}</td><td>${ch(F.tresMeses)}</td><td>${ch(F.unAnyo)}</td></tr>`).join('')+
  `</tbody></table></div><div class="sm" style="margin-top:8px">${Pd.nota}</div><div class="sm" style="margin-top:8px">Evolución de la predicción de la media:</div><div id="pr" style="margin-top:8px"></div></div>`}
// Zapatillas, estado de entrenamiento y equilibrio de carga (spec 0055). Cálculos en ui/forma.js
function garminCards(){
 const hoy=iso(new Date()),esc=t=>String(t).replace(/</g,'&lt;');
 const dia=f=>f===hoy?'<div class="sm">Dato de hoy</div>':`<div class="sm" style="color:var(--warn)">⚠️ Dato del ${fD(f+' 00:00')}: no es de hoy</div>`;
 const vacia='<div class="sm">Todavía no hay datos de Garmin. Aparecerán tras sincronizar.</div>';
 const Z=zapatillasDatos(),E=estadoDatos(),Q=equilibrioDatos();
 const z=`<div class="card c4"><h2>Zapatillas</h2>`+(!Z?vacia:Z.pares.map(p=>`<div style="margin-bottom:10px"><b>${esc(p.nombre)}</b><div style="font-size:26px;font-weight:700">${fN(p.km,1)} <span class="sm">km${p.limite_km?' de '+p.limite_km:''}</span></div>`+
   (p.pct==null?'':`<div class="bar" role="img" aria-label="${p.pct} % del límite"><i style="width:${p.pct}%;background:var(--${p.estado})"></i></div>`)+
   (p.actividades!=null?`<div class="sm">${p.actividades} actividades</div>`:'')+(p.aviso?`<div class="sm" style="color:var(--${p.estado});font-weight:600">⚠️ ${p.aviso}</div>`:'')+`</div>`).join('')+dia(Z.fecha))+`</div>`;
 const e=`<div class="card c4"><h2>Estado de entrenamiento</h2>`+(!E?vacia:`<div style="font-size:26px;font-weight:700">${esc(E.titulo)}</div>${dia(E.fecha)}<div class="kp" style="margin-bottom:0">${E.filas.map(([b,t])=>`<div><b>${esc(b)}</b><span>${t}</span></div>`).join('')}</div><div class="sm" style="margin-top:6px">Valoración de Garmin; puede no coincidir con la del Resumen.</div>`)+`</div>`;
 const q=`<div class="card c4"><h2>Equilibrio de carga <small style="text-transform:none;letter-spacing:0">· 4 semanas</small></h2>`+(!Q?vacia:(Q.titulo?`<div style="font-size:18px;font-weight:700">${esc(Q.titulo)}</div>`:'')+dia(Q.fecha)+
   Q.filas.map(f=>`<div style="margin-top:10px"><div style="display:flex;justify-content:space-between;gap:8px"><b>${f.nombre}</b><span>${f.valor??'–'}</span></div>`+
    `<div style="position:relative;height:10px;border-radius:5px;background:var(--bd);overflow:hidden;margin:4px 0" role="img" aria-label="${f.nombre}: ${f.valor??'sin dato'}${f.situacion?', '+f.situacion+' del objetivo':''}"><i style="position:absolute;left:0;top:0;bottom:0;width:${f.pct}%;background:var(--${f.estado})"></i><i style="position:absolute;top:0;bottom:0;left:${f.desde}%;width:${f.ancho}%;border:2px solid var(--tx);border-radius:3px;opacity:.6"></i></div>`+
    `<div class="sm">${f.situacion?`${f.situacion[0].toUpperCase()+f.situacion.slice(1)} · objetivo ${f.min}–${f.max}`:'Sin objetivo'}</div></div>`).join(''))+`</div>`;
 return `<div class="grid">${z}${e}${q}</div>`}
function renderRd(){
 // Cálculos en ui/forma.js (spec 0034): récords, marcas y series de carrera, los mismos que recibe la app nativa
 const MK=marcasDatos(),{longest,best,me,mc,mv}=MK;
 let h=garminCards()+ltCard()+'<div class="grid">'+vo2Card()+predCard()+
  `<div class="card c4"><h2>Ritmo en carrera <small style="text-transform:none;letter-spacing:0">· media móvil 5</small></h2><div id="g4"></div></div>`+
  `<div class="card c4"><h2>FC media en carrera</h2><div id="g5"></div></div>`+
  `<div class="card c4"><h2>Eficiencia <small style="text-transform:none;letter-spacing:0">· metros por latido</small></h2><div id="g6"></div><div class="sm">Más metros por latido = vas más rápido con el mismo pulso.</div></div>`+
  `<div class="card c12"><h2>Mejores marcas <small style="text-transform:none;letter-spacing:0">· ≈ = estimado proporcional (carrera algo más larga)</small></h2><div id="pb"></div>`+
  `<div class="kp" style="margin-bottom:0">${[longest&&['Carrera más larga',fN((longest.distance/1000),2)+' km',longest],best&&['Mejor ritmo ≥5 km',fP(best.averageSpeed)+' /km',best],
   me&&['Mayor desnivel',Math.round(me.elevationGain)+' m',me],mc&&['Más calorías',Math.round(mc.calories)+' kcal',mc],mv?.vO2MaxValue&&['Mejor VO2 max',mv.vO2MaxValue,mv]]
   .filter(Boolean).map(x=>`<div style="cursor:pointer" onclick="openAct(${x[2].activityId})"><b>${x[1]}</b><span>${x[0]} · ${fD(x[2].startTimeLocal)}</span></div>`).join('')}</div></div></div>`;
 $('#rd').innerHTML=h+`<div class="secT">Recuperación y actividad diaria · 30 días</div>`+recHist()+dailyHist();ltCharts();recCharts();dailyChart();
 const cw=id=>Math.max(260,$(id)?.clientWidth||320);
 const V=PL.vo2||[];if(V.length&&$('#vo'))line($('#vo'),V.map(r=>+new Date(r.fecha+'T00:00')),[{y:V.map(r=>r.valor),color:'#0ea5e9',fmt:v=>fN(v,1),label:'VO2 max'}],{W:cw('#vo'),h:140,xfmt:xfY,dots:V.length<=60});// diario (spec 0068): con muchos valores, solo la línea
 const P=(predDatos()||{serie:[]}).serie;if(P.length>1&&$('#pr'))line($('#pr'),P.map(r=>+new Date(r.fecha+'T00:00')),[{y:P.map(r=>r.media&&r.media/60),color:'#6366f1',fmt:v=>fT(v*60),label:'Media maratón'}],{W:cw('#pr'),h:140,invert:true,xfmt:xfY,dots:P.length<=60});
 // ritmo, FC y eficiencia
 const CS=carrerasSeries();
 const rx=CS.inicio.map(s=>+new Date(s.replace(' ','T'))),xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'});
 line($('#g4'),rx,[{y:CS.ritmo,color:'#f9731655',fmt:fmM,label:'Ritmo'},{y:CS.ritmoMedia,color:'#f97316',fmt:fmM,label:'Media móvil'}],{W:cw('#g4'),h:160,invert:true,xfmt:xf});
 line($('#g5'),rx,[{y:CS.fc,color:'#ef4444',fmt:v=>Math.round(v)+' ppm',label:'FC media'}],{W:cw('#g5'),h:160,xfmt:xf});
 line($('#g6'),rx,[{y:CS.ef,color:'#16a34a55',fmt:v=>fN(v,2)+' m',label:'Metros/latido'},{y:CS.efMedia,color:'#16a34a',fmt:v=>fN(v,2)+' m',label:'Media móvil'}],{W:cw('#g6'),h:160,xfmt:xf});
 // mejores marcas
 const PB=MK.marcas;
 if(!PB.some(p=>p[0]===st.pbd))st.pbd=PB[0]?.[0];
 const cur=PB.find(p=>p[0]===st.pbd);
 $('#pb').innerHTML=`<div class="chips" style="padding:0 0 10px">${PB.map(p=>`<button class="chip ${p[0]===st.pbd?'on':''}" data-d="${p[0]}">${p[0]} <em>${p[2][0].ap?'≈ ':''}${fT(p[2][0].t)}</em></button>`).join('')}</div>`+
  (cur?`<div class="tw"><table><thead><tr><th>#</th><th>Tiempo</th><th>Ritmo</th><th>Fecha</th><th style="text-align:left">Carrera</th><th>Distancia</th></tr></thead><tbody>${cur[2].map((e,i)=>`<tr style="cursor:pointer" onclick="openAct(${e.r.activityId})"><td>${['🥇','🥈','🥉'][i]||i+1}</td><td><b>${e.ap?'≈ ':''}${fT(e.t)}</b></td><td>${fP(cur[1]/e.t)} /km</td><td>${fD(e.r.startTimeLocal)}</td><td style="text-align:left;max-width:260px;overflow:hidden;text-overflow:ellipsis">${e.r.activityName||''}</td><td>${fN((e.r.distance/1000),2)} km</td></tr>`).join('')}</tbody></table></div>`:'<div class="empty">Sin carreras</div>');
 document.querySelectorAll('#pb .chip').forEach(b=>b.onclick=()=>{st.pbd=b.dataset.d;renderRd()});
}

