/* ---------- HOY: recuperación ---------- */
// PL.health: objetos {fecha, sueno_h, sueno_pts, profundo_h, rem_h, vfc, vfc_7d, vfc_estado, vfc_baja, vfc_alta, fc_reposo, bb_despertar, bb_max, bb_min, estres} (spec 0007)
/*__SALUD_JS__*/
function recovery(){
 // Cálculo en ui/salud.js (spec 0034), el mismo que recibe la app nativa; aquí solo se pinta
 const R=recuperacionDatos();if(!R)return {ver:'',rest:''};
 const col='var(--'+R.estado+')';
 const cmp=(x,u)=>{if(!x)return '';if(!x.d)return `<small>= media 7 días</small>`;
  return `<small style="color:${x.bueno?'var(--ok)':'var(--bad)'}">${x.d>0?'+':'−'}${fR(Math.abs(x.d))}${u} vs media 7 días</small>`};
 // franja compacta (spec 0030): las cuatro métricas de recuperación en una sola tarjeta
 const tile=(lab,val,sub,extra='')=>`<div class="rsi"><span>${lab}</span><b>${val}</b><small>${sub}</small>${extra?'<br>'+extra:''}</div>`;
 const S=R.sueno,V=R.vfc,P=R.pulso,B=R.bb;
 const sl=S?tile('Sueño · '+(S.fresca?'anoche':fdS(S.fecha)),fH(S.h),(S.pts!=null?`puntuación ${S.pts}/100 · `:'')+`profundo ${fH(S.profundo_h)} · REM ${fH(S.rem_h)}`,cmp(S.dif,' h')):'';
 const hv=V?tile('VFC nocturna · '+(V.fresca?'anoche':fdS(V.fecha)),V.ms+' <small>ms</small>',`${V.estado}${V.baja?` · tu rango ${V.baja}–${V.alta} ms`:''}`,V.media7?`<small>media 7 días: ${V.media7} ms</small>`:''):'';
 const rh=P?tile('Pulso en reposo · '+(P.fresca?'hoy':fdS(P.fecha)),P.ppm+' <small>ppm</small>',P.media7?`media 7 días: ${Math.round(P.media7)} ppm`:'',cmp(P.dif,' ppm')):'';
 const bb=tile('Body Battery · '+(B.fresca?'hoy':B.fecha?fdS(B.fecha):'sin datos'),(B.valor??'–')+'',B.despertar?`al despertar · mín. ${B.min??'–'}`:`${B.fresca?'máx. de hoy':'máx. del día'} · mín. ${B.min??'–'}`,B.estresAyer!=null?`<small>estrés medio ayer: ${B.estresAyer}</small>`:'');
 // Valoración (va en la portada, justo bajo la sesión de hoy: spec 0008) y resto de la recuperación
 const ver=`<div class="card h-rec" style="border-left:4px solid ${col}"><h2>Recuperación · ¿entreno como está previsto?</h2>`+
  `<div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"><span style="width:14px;height:14px;border-radius:50%;background:${col};flex:none"></span><b style="font-size:18px">${R.titulo}</b><span class="sm">${R.motivos.length?'Motivo: '+R.motivos.join(' · '):R.texto}</span></div>`+
  (R.faltan?`<div class="sm" style="margin-top:6px">⚠️ ${R.faltan}</div>`:'')+
  `</div>`;
 return {ver,rest:`<div class="grid"><div class="card c12"><h2>Cómo estás</h2><div class="rsg">${sl}${hv}${rh}${bb}</div></div></div>`}}
// gráficas de 30 días de recuperación: en Forma (spec 0030), con leyenda de colores del sueño
function recHist(){if(!(PL.health||[]).length)return '';
 const lg=[['var(--ok)','≥ 80 bueno'],['var(--warn)','60–79 regular'],['var(--bad)','< 60 flojo'],['var(--neutral)','sin datos']];
 return `<div class="grid"><div class="card c6"><h2>Sueño · 30 días</h2><div id="h1"></div><div class="slg">Puntuación: ${lg.map(x=>`<span><i style="background:${x[0]}"></i>${x[1]}</span>`).join('')}</div></div>`+
  `<div class="card c6"><h2>VFC nocturna y pulso en reposo · 30 días</h2><div id="h2"></div></div></div>`}
function recCharts(){
 const H=(PL.health||[]).slice(-30);if(!H.length||!$('#h1'))return;
 const sc=s=>'var(--'+nivelSueno(s)+')';  // umbrales en ui/forma.js
 bars($('#h1'),H.map(r=>[r.fecha,r.sueno_h||0,r.fecha.slice(8)+'/'+r.fecha.slice(5,7),fdS(r.fecha)+(r.sueno_h==null?' · sin datos':` · puntuación ${r.sueno_pts??'–'}`)]),{fmt:v=>fH(v),colors:H.map(r=>sc(r.sueno_pts)),h:170,paso:[1,2,3],tfmt:v=>Math.round(v)+' h'});
 const el=$('#h2');line(el,H.map(r=>+new Date(r.fecha+'T00:00')),[{y:H.map(r=>r.vfc),color:'#0ea5e9',fmt:v=>Math.round(v)+' ms',label:'VFC'},{y:H.map(r=>r.fc_reposo),color:'#ef4444',fmt:v=>Math.round(v)+' ppm',label:'FC reposo'}],
  {W:Math.max(300,el.clientWidth||640),h:170,xfmt:v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'}),dots:true})}
// cuándo se habló con Garmin por última vez (spec 0052)
function syncLinea(){const S=sincronizacionDatos();
 return `<div class="sm" style="margin-top:12px">${S.texto}${S.aviso?` <b style="color:var(--warn)">⚠️ ${S.aviso}</b>`:''}</div>`}
function renderHoy(){const R=recovery();$('#hoy').innerHTML=syncLinea()+hero(R.ver)+R.rest+daily()}

