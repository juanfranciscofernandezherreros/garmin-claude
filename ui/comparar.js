/* Comparar entrenamientos (spec 0081): métricas por deporte, diferencias respecto a la actividad más antigua, colores,
   avisos, resumen por reglas y texto para copiar en Claude. Devuelve datos y textos, no HTML. Sin DOM y sin red.
   generar_dashboard.py lo incrusta después de ui/actividad.js; comprobar.py comparar lo prueba con Node (ui/comparar_pruebas.js).
   Necesita fN, fT y ti() globales (ui/formato.js y ui/tipos.js). */
// Umbrales de la tabla de interpretación (supuestos de la spec 0081), en un solo sitio
const CMP_U={dist:20,desnM:50,desnPct:30,igual:1,ritmoFc:3,barra:50};
// Familias de tipos de Garmin y métricas de cada una, en orden
const CMP_FAM={
 ritmo:{tipos:['running','treadmill_running','trail_running','track_running','walking','hiking'],m:['dist','tiempo','ritmo','fc','fcmax','desnivel','kcal']},
 velocidad:{tipos:['cycling','indoor_cycling','road_biking','mountain_biking','gravel_cycling','virtual_ride'],m:['dist','tiempo','velocidad','fc','fcmax','desnivel','kcal']},
 natacion:{tipos:['lap_swimming','open_water_swimming','swimming'],m:['dist','tiempo','ritmo100','fc','fcmax','kcal']},
 sinDistancia:{tipos:['strength_training','pilates','yoga','paddelball','padel','hiit','cardio','indoor_cardio','fitness_equipment','breathwork'],m:['tiempo','fc','fcmax','kcal']}};
// Etiqueta, unidad de la diferencia y sentido de mejora (-1: menos es mejor, 1: más es mejor, 0: no se interpreta)
const CMP_M={dist:['Distancia',0],tiempo:['Tiempo',0],ritmo:['Ritmo medio',-1],velocidad:['Velocidad media',1],ritmo100:['Ritmo medio',-1],
 fc:['FC media',-1],fcmax:['FC máxima',0],desnivel:['Desnivel positivo',0],kcal:['Calorías',0]};
// Con artículo, para las frases del resumen
const CMP_ART={dist:'la distancia',tiempo:'el tiempo',ritmo:'el ritmo medio',ritmo100:'el ritmo medio',velocidad:'la velocidad media',fc:'la FC media',fcmax:'la FC máxima',desnivel:'el desnivel',kcal:'las calorías'};
const cmpMayus=t=>t[0].toUpperCase()+t.slice(1);
const cmpNum=v=>v==null||isNaN(v)?null:+v;
// Familia de un tipo; los que no están en la tabla son «otros»
function familiaComparar(tipo){for(const k in CMP_FAM)if(CMP_FAM[k].tipos.includes(tipo))return k;return 'otros'}
// Métricas de una pareja: las de su familia; en «otros», distancia y desnivel solo si las dos los tienen
function metricasComparar(a,b){const f=familiaComparar(a.type);if(f!=='otros')return CMP_FAM[f].m;
 return ['tiempo',...(a.distance>0&&b.distance>0?['dist']:[]),'fc','fcmax',...(a.elevationGain!=null&&b.elevationGain!=null?['desnivel']:[]),'kcal']}
// Valor de una métrica en su unidad de comparación (redondeado como se enseña); null si no hay dato
function valorComparar(r,k){const v=cmpNum({dist:r.distance,tiempo:r.duration,ritmo:r.averageSpeed,velocidad:r.averageSpeed,ritmo100:r.averageSpeed,
  fc:r.averageHR,fcmax:r.maxHR,desnivel:r.elevationGain,kcal:r.calories}[k]);if(v==null)return null;
 if(k==='dist')return Math.round(v/10)/100;                       // km con 2 decimales
 if(k==='ritmo')return v>0.3?Math.round(1000/v):null;              // s/km
 if(k==='ritmo100')return v>0.1?Math.round(100/v):null;            // s/100 m
 if(k==='velocidad')return Math.round(v*36)/10;                    // km/h con 1 decimal
 return Math.round(v)}
// Signo para mostrar: «+», «−» (signo menos) o nada
const cmpSigno=v=>v>0?'+':v<0?'−':'';
// Valor y diferencia con su unidad, en español
function fmtValorCmp(k,v){if(v==null)return 'Sin datos';
 return {dist:fN(v,2)+' km',tiempo:fT(v),ritmo:fT(v)+' /km',ritmo100:fT(v)+' /100 m',velocidad:fN(v,1)+' km/h',fc:v+' ppm',fcmax:v+' ppm',desnivel:v+' m',kcal:v+' kcal'}[k]}
function fmtDifCmp(k,d){if(d==null)return '';const a=Math.abs(d),s=cmpSigno(d);
 if(k==='ritmo'||k==='ritmo100'){const u=k==='ritmo'?'/km':'/100 m';return s+(a<60?a+' s'+u:fT(a)+' min'+u)}
 return s+{dist:fN(a,2)+' km',tiempo:fT(a),velocidad:fN(a,1)+' km/h',fc:a+' ppm',fcmax:a+' ppm',desnivel:a+' m',kcal:a+' kcal'}[k]}
const fmtPctCmp=p=>p==null?'—':cmpSigno(Math.round(p*100))+fN(Math.abs(p),2)+' %';
// Condiciones parecidas y avisos de cautela por distancia o desnivel
function condicionesComparar(ref,nueva,fam){const avisos=[];let parecidas=fam!=='sinDistancia';
 const d0=valorComparar(ref,'dist'),d1=valorComparar(nueva,'dist');
 if(fam!=='sinDistancia'){
  if(d0>0&&d1>0){if(Math.abs(d1-d0)/d0*100>CMP_U.dist){parecidas=false;avisos.push(`Las distancias son muy distintas (${fN(d0,2)} km frente a ${fN(d1,2)} km): el ritmo y el pulso no se pueden comparar sin cautela.`)}}
  else parecidas=false;
  const e0=valorComparar(ref,'desnivel'),e1=valorComparar(nueva,'desnivel');
  if(e0!=null&&e1!=null){const de=Math.abs(e1-e0),base=Math.max(e0,e1);
   if(de>CMP_U.desnM&&base>0&&de/base*100>CMP_U.desnPct){parecidas=false;avisos.push(`El desnivel es muy distinto (${e0} m frente a ${e1} m): el terreno cambia el ritmo y el pulso.`)}}}
 return {parecidas,avisos}}
// La comparación completa de dos actividades (la referencia es la más antigua). Ver specs/0081-comparar-entrenamientos/data-model.md
function compararActividades(a,b){
 if(a.type!==b.type)return {comparable:false,motivo:`No son comparables: ${ti(a.type)[0]} y ${ti(b.type)[0]}. Solo se comparan actividades del mismo deporte.`};
 const [ref,nueva]=a.startTimeLocal<=b.startTimeLocal?[a,b]:[b,a],fam=familiaComparar(ref.type);
 const dias=Math.round((new Date(nueva.startTimeLocal.slice(0,10)+'T00:00')-new Date(ref.startTimeLocal.slice(0,10)+'T00:00'))/864e5);
 const {parecidas,avisos}=condicionesComparar(ref,nueva,fam);
 const filas=metricasComparar(ref,nueva).map(k=>{const v0=valorComparar(ref,k),v1=valorComparar(nueva,k),sinDatos=v0==null||v1==null;
  const dif=sinDatos?null:Math.round((v1-v0)*100)/100,pct=sinDatos||!v0?null:(v1-v0)/v0*100,dir=CMP_M[k][1];
  const sentido=sinDatos||!dir?null:pct!=null&&Math.abs(pct)<CMP_U.igual||dif===0?'igual':(dif*dir>0?'mejor':'peor');
  return {clave:k,etiqueta:CMP_M[k][0],ref:v0,nueva:v1,dif,pct,sentido,sinDatos,color:'neutral',barra:pct==null?0:Math.max(-CMP_U.barra,Math.min(CMP_U.barra,pct))}});
 // colores: ritmo o velocidad con condiciones parecidas; FC media además con el ritmo igual o mejor
 const rit=filas.find(f=>['ritmo','velocidad','ritmo100'].includes(f.clave)&&!f.sinDatos);
 const ritmoNoPeor=rit&&rit.pct!=null&&rit.pct*CMP_M[rit.clave][1]>=-CMP_U.ritmoFc;
 filas.forEach(f=>{if(!parecidas||!f.sentido||f.sentido==='igual')return;
  if(f===rit||(f.clave==='fc'&&ritmoNoPeor))f.color=f.sentido==='mejor'?'ok':'bad'});
 return {comparable:true,ref,nueva,deporte:ti(ref.type)[0],dias,parecidas,avisos,filas}}
// Frase de una fila con color o con un cambio neutro
function fraseFilaCmp(f){const de=`de ${fmtValorCmp(f.clave,f.ref)} a ${fmtValorCmp(f.clave,f.nueva)}`,p=f.pct==null?'':`, ${fmtPctCmp(f.pct)}`,art=CMP_ART[f.clave],d=fmtDifCmp(f.clave,f.dif).replace(/^[+−]/,'');
 if(f.clave==='fc')return f.sentido==='mejor'?`La FC media ha bajado ${d} (${de}${p}) con un ritmo igual o mejor y en condiciones parecidas.`:`La FC media ha subido ${d} (${de}${p}) con un ritmo igual o mejor y en condiciones parecidas.`;
 if(f.color!=='neutral')return `${cmpMayus(art)} ha ${f.sentido==='mejor'?'mejorado':'empeorado'} ${d} (${de}${p}).`;
 return `${cmpMayus(art)} ${f.clave==='kcal'?'pasan':'pasa'} ${de}${f.pct==null?'':` (${fmtPctCmp(f.pct)})`}.`}
// Resumen en lenguaje sencillo (3–5 frases), solo con las cifras de la comparación; sin consejos médicos ni predicciones
function resumenComparacion(c){if(!c||!c.comparable)return [c?c.motivo:'No hay comparación.'];
 const F=[],dia=c.dias===1?'1 día':`${c.dias} días`;
 F.push(`Comparas dos actividades de ${c.deporte.toLowerCase()} separadas por ${dia}; la referencia es la más antigua.`);
 if(c.avisos.length)F.push(c.avisos[0]);
 const conColor=c.filas.filter(f=>f.color!=='neutral').sort((x,y)=>Math.abs(y.pct||0)-Math.abs(x.pct||0));
 conColor.forEach(f=>F.push(fraseFilaCmp(f)));
 const rit=c.filas.find(f=>['ritmo','velocidad','ritmo100'].includes(f.clave));
 if(rit&&rit.sentido==='igual')F.push(`${rit.clave==='velocidad'?'La velocidad media es prácticamente la misma':'El ritmo medio es prácticamente el mismo'} (${fmtValorCmp(rit.clave,rit.ref)} y ${fmtValorCmp(rit.clave,rit.nueva)}).`);
 else if(!conColor.length&&rit&&!rit.sinDatos&&!c.parecidas)F.push(`${fraseFilaCmp(rit).replace(/\.$/,'')}, pero con condiciones distintas no se puede decir si es mejor o peor.`);
 const neutras=c.filas.filter(f=>f.color==='neutral'&&f!==rit&&!f.sinDatos&&f.pct!=null&&Math.abs(f.pct)>=CMP_U.igual).sort((x,y)=>Math.abs(y.pct)-Math.abs(x.pct));
 if(neutras.length&&F.length<5)F.push('Además, '+neutras.slice(0,2).map(f=>{const t=fraseFilaCmp(f).replace(/\.$/,'');return t[0].toLowerCase()+t.slice(1)}).join(', y ')+'.');
 const sin=c.filas.filter(f=>f.sinDatos).map(f=>CMP_ART[f.clave]);
 if(sin.length&&F.length<5)F.push(`Sin datos de ${sin.length>1?sin.slice(0,-1).join(', ')+' y '+sin[sin.length-1]:sin[0]} en alguna de las dos.`);
 if(!conColor.length&&!c.avisos.length&&!(rit&&rit.sentido==='igual')&&F.length<5)F.push('Con estas cifras no hay un cambio claro de rendimiento.');
 return F.slice(0,5)}
// Texto para pegar en Claude a mano (opción C): deporte, métricas y diferencias; sin nombre, fecha exacta ni lugar
function textoParaClaude(c){if(!c||!c.comparable)return '';
 const L=c.filas.map(f=>f.sinDatos?`- ${f.etiqueta}: sin datos`:`- ${f.etiqueta}: ${fmtValorCmp(f.clave,f.ref)} → ${fmtValorCmp(f.clave,f.nueva)} (${fmtDifCmp(f.clave,f.dif)||'0'}, ${fmtPctCmp(f.pct)})`);
 return [`Compara estas dos actividades de ${c.deporte.toLowerCase()} de mi reloj Garmin y explícame en lenguaje sencillo qué ha mejorado, qué ha empeorado y qué no se puede concluir.`,
  'Usa solo estos datos: no inventes métricas, no hagas predicciones ni des consejos médicos.','',
  `Primera actividad (referencia) → segunda, ${c.dias===1?'1 día':c.dias+' días'} después:`,...L,
  ...(c.avisos.length?['','Avisos:',...c.avisos.map(a=>'- '+a)]:[])].join('\n')}
// Marcar o desmarcar una actividad en la selección (máximo 2, mismo deporte): {sel, aviso}
function marcarComparar(sel,r){if(sel.some(x=>x.activityId===r.activityId))return {sel:sel.filter(x=>x.activityId!==r.activityId),aviso:null};
 if(sel.length&&sel[0].type!==r.type)return {sel,aviso:`No son comparables: ${ti(sel[0].type)[0]} y ${ti(r.type)[0]}. Elige otra actividad de ${ti(sel[0].type)[0].toLowerCase()}.`};
 if(sel.length>=2)return {sel,aviso:'Ya hay dos marcadas: desmarca una para cambiarla.'};
 return {sel:[...sel,r],aviso:null}}
// Aviso de la lista en modo de comparación (L: actividades del filtro; sel: marcadas); null si no hace falta
function avisoComparar(L,sel){if(!L.length)return 'No hay actividades para comparar con estos filtros.';
 if(sel.length===1&&L.filter(r=>r.type===sel[0].type).length<2)return `Solo hay una actividad de ${ti(sel[0].type)[0].toLowerCase()} con estos filtros: hacen falta al menos dos del mismo deporte.`;
 const n={};L.forEach(r=>n[r.type]=(n[r.type]||0)+1);
 if(!Object.values(n).some(v=>v>=2))return 'Hacen falta al menos dos actividades del mismo deporte para comparar.';
 return null}
