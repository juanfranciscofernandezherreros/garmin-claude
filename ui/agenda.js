/* Cálculos de la Agenda (spec 0034): valoración de cada día (agVerdict) y datos de los días, semanas y actividades.
   Fuente única para el dashboard y la app nativa. build_dashboard.py lo incrusta antes de renderAg() y
   ui/exportar_app.js lo ejecuta con Node. Necesita PL, D, dayPlan() y ui/formato.js. Sin DOM. */
const HRVS={BALANCED:'equilibrada',UNBALANCED:'desequilibrada',LOW:'baja',POOR:'muy baja'};
function agVerdict(k,p,a,h,today,M){
 const runs=a.filter(r=>RUN(r.type)),other=a.filter(r=>!RUN(r.type)),km=runs.reduce((x,r)=>x+r.distance/1000,0);
 const runPlan=p&&['q','e','l','r'].includes(p.t),restPlan=!p||['rest','x'].includes(p.t);
 let v,c;
 if(k>today){v='Próximo';c='var(--neutral)'}
 else if(k===today&&!a.length){v='Pendiente';c='var(--neutral)'}
 else if(runPlan){
  if(runs.length){const q=p.km?km/p.km:1;
   [v,c]=!p.km||(q>=.85&&q<=1.2)?['Cumplido','var(--ok)']:q<.85?[`Más corto (${fN(km,1)} de ${p.km} km)`,'var(--warn)']:[`Más largo (${fN(km,1)} de ${p.km} km)`,'var(--warn)']}
  else if(a.length){v='Cambiado por '+ti(other[0].type)[0].toLowerCase();c='var(--warn)'}
  else{v='No hecho';c='var(--bad)'}}
 else if(!p){v=a.length?'Hecho':'Sin plan';c=a.length?'var(--ok)':'var(--neutral)'}
 else if(restPlan){
  if(a.length){v=p.t==='x'?'Actividad libre hecha':'Extra en día de descanso';c=p.t==='x'?'var(--ok)':'var(--warn)'}
  else{v='Descanso';c='var(--neutral)'}}
 else{if(other.length){v='Cumplido';c='var(--ok)'}else if(runs.length){v='Cambiado por carrera';c='var(--warn)'}else{v='No hecho';c='var(--bad)'}}
 if(k>today)return {v,c,txt:''};
 // Intensidad frente a lo que pide la sesión: límites de FC escritos en el plan («< 130», «por debajo de ~150»)
 const lim=[];
 (p?[[p.label,''],...(p.st||[])]:[]).forEach(s=>{const t=s[0]+' '+s[1],m=t.match(/(?:<|por debajo de ~?)\s*(\d{3})/);
  if(m)lim.push([+m[1],/spinning|cycling|bici/i.test(t)?'bike':/rodaje|carrera|\bkm\b/i.test(t)?'run':''])});
 if(p&&['e','l'].includes(p.t)&&!lim.length)lim.push([150,'run']);
 const bike=r=>/cycling|spinning/.test(r.type);
 const soft=p&&(['e','l','px','x','rest','bk'].includes(p.t)||/suave|regenerativ|recuperaci/i.test(p.label));
 const hard=[];
 a.forEach(r=>{const nm=ti(r.type)[0].toLowerCase(),L=lim.find(l=>!l[1]||(l[1]==='bike'?bike(r):RUN(r.type)));
  if(L&&r.averageHR>L[0]+3)hard.push(`${nm} con FC media ${Math.round(r.averageHR)}, por encima del límite de ${L[0]} que pedía el plan`);
  else if(soft&&r.aerobicTrainingEffect>=3.5)hard.push(`${nm} con TE ${fN(r.aerobicTrainingEffect,1)}, más de lo que pedía un día suave`)});
 if(hard.length&&c==='var(--ok)'){v='Hecho, más intenso';c='var(--warn)'}
 const T=[],maxTE=Math.max(0,...a.map(r=>r.aerobicTrainingEffect||0));
 // Qué hiciste y si encaja con el plan
 if(a.length){
  T.push('Hiciste '+a.map(r=>`${ti(r.type)[0].toLowerCase()} (${r.distance>500?fN((r.distance/1000),1)+' km, ':''}${fT(r.duration)}${r.averageHR?', FC '+Math.round(r.averageHR):''})`).join(' y ')+'.');
  if(hard.length)T.push('Ojo: '+hard.join('; ')+'.');
  else if(p&&p.t==='r'&&runs.length)T.push('Carrera completada.');
  else if(p&&p.t==='q'&&runs.length)T.push(maxTE>=3?'Buena sesión de calidad: le diste el estímulo que buscaba.':'Sesión de calidad algo floja de estímulo (TE por debajo de 3).');
  else if(c==='var(--ok)'&&p)T.push('La intensidad encaja con lo que pedía el plan.');
  else if(c==='var(--warn)'&&p&&!restPlan&&v!=='Cumplido')T.push(`El plan era «${p.label}».`);
 }else if(k===today)T.push(p?`Hoy toca ${lc(p.label)}${p.km?' ('+p.km+' km)':''}.`:'Hoy no hay nada planificado.');
 else if(p&&!restPlan)T.push(`No registraste la sesión prevista («${p.label}»). No hace falta recuperarla: sigue el plan.`);
 // Cómo llegaste de recuperación
 const bad=h&&((h.sueno_pts!=null&&h.sueno_pts<60)||(h.bb_despertar!=null&&h.bb_despertar<35)||h.vfc_estado==='LOW'||h.vfc_estado==='POOR');
 if(h&&(h.sueno_h!=null||h.bb_despertar!=null)){
  const parts=[h.sueno_h!=null?`dormiste ${fH(h.sueno_h)}${h.sueno_pts!=null?' ('+h.sueno_pts+' pts)':''}`:'',h.vfc_estado?'VFC '+(HRVS[h.vfc_estado]||h.vfc_estado.toLowerCase()):'',h.bb_despertar!=null?`Body Battery ${h.bb_despertar} al despertar`:''].filter(Boolean).join(', ');
  const good=h.sueno_pts>=75&&h.bb_despertar>=70&&!bad;
  T.push(parts.charAt(0).toUpperCase()+parts.slice(1)+(bad?': recuperación justa'+(k===today?', baja un punto la intensidad hoy.':'.'):good?': llegaste bien recuperado.':'.'))}
 // Consejo para el día siguiente (solo ayer y hoy)
 const nd=new Date(k+'T00:00');nd.setDate(nd.getDate()+1);const nk=iso(nd),N=M[nk];
 const yd=new Date(today+'T00:00');yd.setDate(yd.getDate()-1);
 // Si el día siguiente es hoy y ya hay algo hecho, el consejo sobra: la sesión está en la tarjeta de hoy (spec 0070)
 const hoyHecho=nk===today&&D.some(r=>r.startTimeLocal.slice(0,10)===today);
 if(N&&k>=iso(yd)&&!hoyHecho){
  const lb=lc(N.label),pre=nk===today?'Hoy toca':'Mañana toca',loaded=hard.length||maxTE>=3.5||bad;
  T.push(`${pre} ${lb}${N.km?' ('+N.km+' km)':''}`+(loaded?(['q','l','r'].includes(N.t)?': llega con las piernas frescas, el resto del día suave y prioriza dormir.':['hx','gym','end','str'].includes(N.t)?': mantén la clase moderada y sin cargar piernas.':': buen día para recuperar.'):N.t==='rest'?': aprovecha para descansar.':'.'))}
 return {v,c,txt:T.join(' ')}}
// Datos de la Agenda: los días desde hoy hacia atrás (n como máximo) con su plan, actividades, salud y valoración
function agendaDatos(n,hoy){
 const M=dayPlan(),today=hoy||iso(new Date()),H={},S={},A={};
 (PL.health||[]).forEach(r=>H[r.fecha]=r);(PL.stats||[]).forEach(r=>S[r.fecha]=r);
 D.forEach(r=>{const k=dayKey(r.startTimeLocal);(A[k]=A[k]||[]).push(r)});
 Object.values(A).forEach(a=>a.sort((x,y)=>x.startTimeLocal<y.startTimeLocal?-1:1));
 const first=[...Object.keys(H),...Object.keys(A)].sort()[0]||today,ks=[];
 for(let i=0;i<n;i++){const d=new Date(today+'T00:00');d.setDate(d.getDate()-i);const k=iso(d);if(k<first)break;ks.push(k)}
 // Próximos días (spec 0008): los dos siguientes con plan
 const fut=[1,2].map(i=>{const d=new Date(today+'T00:00');d.setDate(d.getDate()+i);return iso(d)}).filter(k=>M[k]);
 const dias=ks.map(k=>{const p=M[k],a=A[k]||[];return {k,p,a,h:H[k],s:S[k],R:agVerdict(k,p,a,H[k],today,M)}});
 return {M,today,first,ks,fut,dias,mas:ks.at(-1)>first}}
// Km de carrera hechos y previstos de la semana que empieza el lunes w
function agendaSemana(w,M){const pk=kmPlanSemana(w,M);let ak=0;for(let i=0;i<7;i++){const d=new Date(w+'T00:00');d.setDate(d.getDate()+i);const k=iso(d);
 D.forEach(r=>{if(dayKey(r.startTimeLocal)===k&&RUN(r.type))ak+=r.distance/1000})}return [ak,pk]}
// Fecha larga con mayúscula: «Martes, 24 de noviembre»
function diaLargo(k){const dl=new Date(k+'T00:00').toLocaleDateString('es',{weekday:'long',day:'numeric',month:'long'});return dl[0].toUpperCase()+dl.slice(1)}
// Fecha corta con mayúscula para «Próximos días»: «Jue 26»
function diaCorto(k){const dl=new Date(k+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric'});return dl[0].toUpperCase()+dl.slice(1)}
// Línea de una actividad en la Agenda: icono, nombre, km, tiempo, ritmo, FC y TE
function lineaActividad(r){return `${ti(r.type)[1]} ${r.activityName||ti(r.type)[0]} · ${r.distance>0?fN((r.distance/1000),2)+' km · ':''}${fT(r.duration)}${RUN(r.type)?' · '+fP(r.averageSpeed)+' /km':''}${r.averageHR?' · FC '+Math.round(r.averageHR):''}${r.aerobicTrainingEffect?' · TE '+fN(r.aerobicTrainingEffect,1):''}`}
// Salud del día en la Agenda: [antes, en negrita, después] de cada dato que haya
function saludDia(hh,s){return [
  hh&&hh.sueno_h!=null?['Sueño ',fH(hh.sueno_h),hh.sueno_pts!=null?' · '+hh.sueno_pts+' pts':'']:null,
  hh&&hh.vfc!=null?['VFC ',hh.vfc+' ms',hh.vfc_estado?' · '+(HRVS[hh.vfc_estado]||hh.vfc_estado.toLowerCase()):'']:null,
  hh&&hh.fc_reposo!=null?['FC reposo ',''+hh.fc_reposo,'']:null,
  hh&&hh.bb_despertar!=null?['Body Battery ',''+hh.bb_despertar,' al despertar']:null,
  hh&&hh.estres!=null?['Estrés ',''+hh.estres,'']:null,
  s?['Pasos ',s.pasos.toLocaleString('es-ES'),'']:null].filter(Boolean)}
