/* Lógica del plan (spec 0033): qué toca cada día y qué hacer. Fuente única para el dashboard y la app nativa.
   build_dashboard.py lo incrusta en el HTML (donde estaba) y ui/exportar_app.js lo ejecuta con Node para android/.
   Necesita las variables globales PL e iso(). No uses el DOM aquí: Node no lo tiene. */
/* ---------- qué hacer cada día ---------- */
// Textos de las sesiones: plan → textos (spec 0013). Aquí solo se decide cuál toca; comprobar.py valida que existan las claves de TS que se usan
let TX=PL.textos,TS=TX.sesiones,TF=TX.frases;
// Plantillas (spec 0019): {hueco} se rellena con el valor dado; un hueco sin valor se deja tal cual para que se vea
const FR=(f,v={})=>f.replace(/\{(\w+)\}/g,(m,k)=>k in v?String(v[k]):m),TPL=(ps,v={})=>ps.map(([a,b])=>[a,FR(b,v)]);
const COL={end:PALETA.carmin,gym:PALETA.purpura,rest:PALETA.gris,str:PALETA.violeta,hx:PALETA.amarillo,q:PALETA.naranja,e:PALETA.turquesa,l:PALETA.indigo,r:PALETA.rojo,px:PALETA.rosa,bk:PALETA.verde,x:PALETA.azul};
const ICO={end:'🫀',gym:'💪',rest:'',str:'🏋️',hx:'🔥',q:'⚡',e:'🏃',l:'🛣️',r:'🏁',px:'🧘',bk:'🚴',x:'🥾'};
// Huecos que anuncian otro día (spec 0056): se rellenan con la sesión real del calendario, así una frase no puede
// anunciar algo distinto de lo que toca. {manana}: el día siguiente; {miercoles}, {jueves}, {sabado}: el próximo
const SIGUIENTES={manana:null,miercoles:3,jueves:4,sabado:6};
function huecosDelCalendario(fecha,M){
 const mas=n=>{const d=new Date(fecha+'T12:00');d.setDate(d.getDate()+n);return d};
 return Object.fromEntries(Object.entries(SIGUIENTES).map(([hueco,semana])=>{
  let n=1;if(semana!=null)while(mas(n).getDay()!==semana)n++;
  const p=M[iso(mas(n))];return [hueco,p?p.label:'fuera del plan']}))}
// Qué hacer en una sesión. Con la fecha, rellena además los huecos del calendario (M: dayPlan(), si ya está hecho)
function steps(p,wk,fecha,M){
 const S=pasosBase(p,wk);
 if(!fecha||!S.some(x=>/\{(manana|miercoles|jueves|sabado)\}/.test(x[1])))return S;
 return TPL(S,huecosDelCalendario(fecha,M||dayPlan()))}
function pasosBase(p,wk){
 if(p.st)return p.st;
 if(p.t==='end')return TS.end;
 if(p.t==='gym'){const ex=TX.gimnasio[p.v].map(x=>p.lite?[x[0],x[1].replace(/^3x/,'2x')]:x);
  if(p.v==='L')return [...TS.gym_L,...ex];
  return [...TPL(TS.gym_intro,{lite:p.lite?TF.gym_lite:'',rutina:p.v}),...ex,...TS.gym_alarma]}
 if(p.t==='px'&&p.label.includes('Zara'))return TS.px_zara;
 if(p.t==='px')return TS.px;
 if(p.t==='bk')return p.label.startsWith('DIF')?TS.bk_dif:TS.bk_cycling;
 if(p.t==='hx'&&p.fv==='soft'&&p.label.includes('Endurance'))return TS.hx_endurance;
 if(p.t==='x'&&p.label.startsWith('Caminata'))return TS.x_caminata;
 if(p.t==='x')return TS.x;
 if(p.t==='e'&&p.label.startsWith('Rodaje regenerativo'))return [...TS.e_regenerativo,...(p.label.includes('Core')?TS.e_regenerativo_core:[])];
 if(p.t==='e'&&p.label.startsWith('Activación opcional'))return TS.e_activacion_opcional;
 if(p.t==='e'&&p.label.startsWith('Activación'))return TS.e_activacion;
 const {n,fase:ph,km,larga:lg,clave:key,cuestas:hill}=wk,light=[1,4,8,13,18].includes(n);
 if(p.t==='q'){const d=PL.detail[n]||[];
  if(p.locked)return TS.q_pendiente;
  return d.length?d:TPL(TS.q_sin_detalle,{label:p.label})}
 if(p.t==='e'){const s=TPL(TS.e_rodaje,{km:p.km});
  if(p.label.includes('rectas'))s.push(...TPL(TS.e_rectas,{rectas:(hill.match(/Mar: ([^.]+)/)||[])[1]||TF.rectas_defecto}));
  if(p.label.includes('fuerza'))s.push(...TS.e_fuerza);
  if(p.label.startsWith('Rodaje fácil + rectas')&&![0,1,3,4,8,12,13,15,17,18,19,20,21].includes(p.w))s.push(...TS.e_funcional);return s}
 if(p.t==='l'){const s=TPL(TS.l_tirada,{km:p.km}),m=hill.match(/(\d+) km a ritmo de media/),e=hill.match(/\+(\d+) m/);
  if(m)s.push(...TPL(TS.l_bloque,{km:m[1]}));
  if(e)s.push(...TPL(TS.l_ondulado,{m:e[1]}));if(/bajada controlada/.test(hill))s.push(...TS.l_bajadas);
  if(p.km>=16)s.push(...TS.l_hidratacion);return s}
 if(p.t==='hx'&&p.fv==='strong19')return TS.hx_strong19;
 if(p.t==='hx'){if(p.fv==='gap')return TS.hx_gap;
  if(p.fv==='up')return TS.hx_up;
  if(p.fv==='soft')return TPL(TS.hx_soft,{porque:p.w===8?TF.hx_soft_descarga:[3,12,15].includes(p.w)?TF.hx_soft_carrera:TF.hx_soft_carga});
  return TPL(TS.hx_full,{clase:p.label.includes('DIF')?FR(TF.hx_full_dif,{clase:p.label.replace('Funcional DIF: ','Clase DIF: ')}):TF.hx_full})}
 if(p.t==='str')return [...TX.fuerza_casa.map(x=>light?[x[0],x[1].replace(/^3x/,'2x')]:x),...TPL(TS.str_semana,{cuestas:hill})];
 if(p.t==='r'){const k=Object.keys(TX.carreras).find(k=>p.label.includes(k));return TX.carreras[k]||TPL(TS.r_otra,{label:p.label})}
 return TS.descanso}

/* ---------- semana tipo y sesiones por fecha ---------- */
function dayPlan(){
 const M={},races={};PL.races.forEach(r=>races[r.fecha]=r);
 PL.weeks.forEach(w=>{const {n,lunes:s,fase:ph,km,larga:lg,clave:key,cuestas:hill,carrera:race}=w,d0=new Date(s+'T00:00');
  const day=i=>{const x=new Date(d0);x.setDate(x.getDate()+i);return iso(x)};
  // Semana tipo (spec 0048): Lun funcional suave · Mar rodaje · Mié calidad · Jue fuerza o descanso · Vie rodaje suave o Pilates · Sáb larga (o cycling) · Dom libre (o carrera)
  const rc=races[day(6)]||null,rkm=rc?parseFloat(rc.distancia.replace(',','.'))||0:0,bike=[1,4,8,20].includes(n);
  // Reparto (spec 0047): lo que no es tirada o carrera se divide entre los demás días de carrera, de modo que sumen el total.
  // De la semana 6 a la 18, si no hay carrera, hay un cuarto día: un rodaje corto el viernes
  // Con «calidad» (spec 0048) el miércoles lleva sus km reales y el resto se reparte entre martes y viernes
  const cuarto=!rc&&n>=6&&n<=18,cal=typeof w.calidad==='number'?w.calidad:null,base=rc?rkm+3:lg;
  let a,b,f;
  if(cal!==null){const r=Math.max(0,+(km-base-cal).toFixed(1));b=cal;a=cuarto?Math.round(r*.55):r;f=cuarto?+(r-a).toFixed(1):0}
  else{const rest=Math.max(0,km-base);f=cuarto?Math.round(rest*.25):0;a=Math.round((rest-f)*(cuarto?.5:.45));b=Math.max(0,Math.round(rest)-f-a)}
  const set=(i,o)=>{M[day(i)]={...o,w:n}};
  // Funcional: 2 clases fuertes por semana (lunes completo, jueves fuerza). Suave en carrera/descarga; nada tras carrera
  set(0,[1,4,13,16].includes(n)?{t:'rest',label:'Descanso / movilidad (vienes de carrera)'}:[17,18,19].includes(n)?{t:'hx',label:'Funcional: solo tren superior y core',km:0,fv:'up'}:[0,20,21].includes(n)?{t:'rest',label:'Descanso'}:[3,8,12,15].includes(n)?{t:'hx',label:'Funcional suave',km:0,fv:'soft'}:{t:'hx',label:'Funcional suave',km:0,fv:'soft'});
  set(1,{t:'e',label:'Rodaje fácil + rectas',km:a});
  // Desde diciembre, la sesión del miércoles la publica el club cada mes
  // La sesión del plan, visible (spec 0048). Si va al club, se apunta su sesión en «dias»
  set(2,{t:'q',label:key.replace(/^Mié:\s*/,''),km:b});
  // Jueves: funcional de fuerza (rutina A/B si no hay clase). Ligero en semanas de carrera y descarga; nada tras la media
  set(3,[0,3,12,15,19].includes(n)?{t:'rest',label:'Descanso (semana de carrera)'}:[1,4,8,13,20,21].includes(n)?{t:'rest',label:'Descanso (semana de recuperación)'}:[17,18].includes(n)?{t:'gym',label:'Funcional: solo tren superior y core',km:0,v:'L'}:{t:'gym',label:'Funcional de fuerza',km:0,v:n%2?'A':'B',lite:n===16});
  set(4,f?{t:'e',label:'Rodaje suave',km:f}:{t:'px',label:'Pilates',km:0});
  set(5,rc?{t:'e',label:'Activación: rodaje corto + rectas',km:3}:lg?{t:'l',label:'Tirada larga',km:lg}:bike?{t:'bk',label:'DIF, Pilates o spinning suave',km:0}:{t:'rest',label:'Descanso'});
  // Domingo: carrera, descanso total en semanas de más carga, o actividad libre suave
  set(6,rc?{t:'r',label:rc.nombre,km:rkm}:[9,10,11,14,16,17].includes(n)?{t:'rest',label:'Descanso total (semana de carga)'}:{t:'x',label:'Libre: senderismo, bici o descanso',km:0});
 });
 // Sesiones concretas por fecha (plan → dias). Van después de la semana tipo para sustituirla; «nota» no se muestra
 Object.entries(PL.dias||{}).forEach(([k,v])=>{const {nota,...d}=v;M[k]=d});
 return M}

/* ---------- primera tarjeta de Hoy (spec 0043) ---------- */
// ¿Está hecho el entrenamiento del día? Carrera a pie: hace falta una carrera; resto: una actividad que no lo sea.
// Descanso y libre nunca cuentan como hechos. acts: actividades de ese día
const sesionHecha=(p,acts)=>{if(!p||['rest','x'].includes(p.t))return false;const run=['q','e','l','r'].includes(p.t);return acts.some(r=>RUN(r.type)===run)};
// Todas las actividades de un día, en orden de realización, y su texto en la tarjeta de Hoy
const hechasDelDia=k=>D.filter(r=>r.startTimeLocal.slice(0,10)===k).sort((a,b)=>a.startTimeLocal.localeCompare(b.startTimeLocal));
const textoHecha=r=>`${r.activityName||ti(r.type)[0]} · ${fT(r.duration||0)}`;
// Qué día enseña la tarjeta: hoy, o mañana si lo de hoy está hecho y mañana está en el plan
function tarjetaHoy(today,M){const d=new Date(today+'T00:00');d.setDate(d.getDate()+1);const sig=iso(d);
 const hecho=!!M[sig]&&sesionHecha(M[today],hechasDelDia(today));
 return {fecha:hecho?sig:today,hecho}}

/* ---------- alimentación de cada día ---------- */
const NUT={hard:['Duro',PALETA.naranja,[2400,2500],[300,330]],mid:['Medio',PALETA.amarillo,[2100,2100],[240,240]],easy:['Suave',PALETA.turquesa,[1800,1900],[180,180]]};
// Sin déficit (spec 0063): toda semana con una carrera del plan y los periodos de textos.sin_deficit
const finSemana=lunes=>{const d=new Date(lunes+'T12:00');d.setDate(d.getDate()+6);return iso(d)};
const semanaConCarrera=w=>!!w&&PL.races.some(r=>r.fecha>=w.lunes&&r.fecha<=finSemana(w.lunes));
function motivoSinDeficit(k,p){
 if(semanaConCarrera(PL.weeks.find(w=>w.n===p.w)))return 'semana de carrera';
 const x=(TX.sin_deficit||[]).find(s=>k>=s.desde&&k<=s.hasta);return x?x.motivo:''}
// Los jueves son el día con menos movimiento del usuario: comida «Suave» salvo sesión dura (spec 0074). getDay(): 4 = jueves
const DIA_SUAVE_NUT=4;
function nutDay(k,p){if(!p)return null;let type=['q','l','r'].includes(p.t)?'hard':['hx','e','str','bk','gym','end'].includes(p.t)?'mid':'easy';
 if(type!=='hard'&&new Date(k+'T12:00').getDay()===DIA_SUAVE_NUT)type='easy';
 const why=motivoSinDeficit(k,p);
 const n=NUT[type],add=why?300:0,r=a=>a[0]===a[1]?'~'+a[0]:a[0]+'–'+a[1];
 const personalizado=TX.nutricion_diaria?.[k];
 if(personalizado)return {type,name:n[0],col:n[1],kcalN:personalizado.kcal,kcal:'~'+personalizado.kcal,hc:'~'+personalizado.hc+' g',why,personalizado};
 return {type,name:n[0],col:n[1],kcalN:(n[2][0]+n[2][1])/2+add,kcal:r(n[2].map(x=>x+add)),hc:r(n[3].map(x=>x+(add?75:0)))+' g',why}}

/* ---------- macrociclo, fases y pestaña Plan (spec 0034) ---------- */
// El objetivo, los bloques y la semana tipo viven en el plan (textos, spec 0063)
let OBJ=TX.objetivo,BLOQUES=TX.bloques||[];
const diaMes=k=>new Date(k+'T12:00').toLocaleDateString('es',{day:'numeric',month:'short'}).replace('.','');
const macro=k=>(BLOQUES.find(b=>k>=b.desde&&k<=b.hasta)||{nombre:''}).nombre;
// Cómo se nombra el momento de un día: la fase de su semana y, aparte, el bloque
const subtituloFase=(k,w)=>[w&&w.fase?'fase '+w.fase:'',macro(k)?'bloque '+macro(k):''].filter(Boolean).join(' · ');
const wkTag=w=>w.carrera?' · semana de carrera':'';
const PH={'Puesta a punto':PALETA.azul,'Recuperación':PALETA.turquesa,'Afinado':PALETA.violeta,'Base':PALETA.verde,'Descarga':PALETA.gris,'Específica':PALETA.naranja,'Específico':PALETA.naranja,'Transición':PALETA.amarillo,'Pico específico':PALETA.rosa,'Competición':PALETA.rojo,'Carrera':PALETA.rojo};
// Fases del plan para «Para qué es este plan»: [fechas, nombre, qué se hace]
let FASES_PLAN=BLOQUES.map(b=>[diaMes(b.desde)+' – '+diaMes(b.hasta),b.nombre,b.texto]);
// Objetivo del plan (HTML con <b>): el mismo texto en el dashboard y en la app nativa
let OBJETIVO_PLAN=OBJ.texto;
let SEMANA_TIPO=TX.semana_tipo+' Pulsa cualquier día del calendario para ver qué hacer y qué comer.';
// Meses que recorre el calendario: de la primera a la última semana del plan
let MESES_PLAN=[PL.weeks[0].lunes.slice(0,7),finSemana(PL.weeks.at(-1).lunes).slice(0,7)];
// Km previstos de la semana que empieza el lunes (spec 0045): el total semanal del plan, el mismo que usa el Resumen.
// Solo fuera de las semanas del plan se suman los días
function kmPlanSemana(lunes,M){const w=PL.weeks.find(x=>x.lunes===lunes);if(w)return w.km;
 let s=0;for(let i=0;i<7;i++){const d=new Date(lunes+'T00:00');d.setDate(d.getDate()+i);const p=M[iso(d)];s+=(p&&p.km)||0}return s}
// Semana del plan que contiene hoy: número, fase, km de carrera y sesión de cada día
function semanaActualPlan(today){
 const cw=PL.weeks.find(w=>{const e=new Date(w.lunes+'T00:00');e.setDate(e.getDate()+7);return today>=w.lunes&&today<iso(e)});if(!cw)return null;
 const M=dayPlan(),d0=new Date(cw.lunes+'T00:00'),dias=[];
 for(let i=0;i<7;i++){const x=new Date(d0);x.setDate(x.getDate()+i);const p=M[iso(x)];dias.push({d:['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][i],label:p.label.replace(/ 🔒/,''),km:p.km||0})}
 return {n:cw.n,fase:cw.fase,bloque:macro(today),km:cw.km,dias}}
/* ---------- coherencia entre pestañas (spec 0063) ---------- */
// Devuelve las contradicciones del plan, en frases. Los kilómetros, la larga y los textos de días solo se miran
// desde la semana en curso: lo ya pasado no se toca
function coherencia(today){
 const M=dayPlan(),E=[],mas=(k,n)=>{const d=new Date(k+'T12:00');d.setDate(d.getDate()+n);return iso(d)},dm=k=>k.slice(8)+'/'+k.slice(5,7);
 PL.races.forEach(r=>{const p=M[r.fecha],n=p&&nutDay(r.fecha,p);if(n&&!n.why)E.push(`${dm(r.fecha)}: hay carrera y la comida sale con déficit`)});
 PL.weeks.forEach(w=>{const ds=[...Array(7)].map((_,i)=>mas(w.lunes,i));
  if(!PH[w.fase])E.push(`Semana del ${dm(w.lunes)}: la fase «${w.fase}» no tiene color`);
  ds.forEach(k=>{if(M[k]&&nutDay(k,M[k]).why==='semana de carrera'&&!semanaConCarrera(w))E.push(`${dm(k)}: sale como semana de carrera y no hay ninguna`)});
  if(finSemana(w.lunes)<today)return;
  const suma=ds.reduce((s,k)=>s+((M[k]&&M[k].km)||0),0);
  if(Math.abs(suma-w.km)>0.05)E.push(`Semana del ${dm(w.lunes)}: los días suman ${fN(suma,1)} km y la semana dice ${fN(w.km,1)}`);
  const larga=Math.max(0,...ds.map(k=>M[k]&&M[k].t==='l'?M[k].km||0:0));
  if(Math.abs(larga-(w.larga||0))>0.05)E.push(`Semana del ${dm(w.lunes)}: la tirada larga del calendario es de ${fN(larga,1)} km y la semana dice ${fN(w.larga||0,1)}`)});
 const B=[...BLOQUES].sort((a,b)=>a.desde.localeCompare(b.desde));
 if(!B.length)E.push('El plan no tiene bloques');
 B.slice(1).forEach((b,i)=>{if(b.desde!==mas(B[i].hasta,1))E.push(`Bloques «${B[i].nombre}» y «${b.nombre}»: hay un hueco o se solapan`)});
 if(B.length&&(B[0].desde>PL.weeks[0].lunes||B.at(-1).hasta<finSemana(PL.weeks.at(-1).lunes)))E.push('Los bloques no cubren todas las semanas del plan');
 // Textos: carreras retiradas y objetivos de media que ya no valen
 const {objetivo,carreras,zara_km,...resto}=TX;
 const sitios=[['objetivo',objetivo.texto],['semana tipo y textos',JSON.stringify(resto)]];
 PL.weeks.filter(w=>finSemana(w.lunes)>=today).forEach(w=>sitios.push([`semana del ${dm(w.lunes)}`,JSON.stringify([w.clave,w.cuestas,w.carrera,PL.detail[w.n]||[]])]));
 Object.keys(M).filter(k=>k>=today).forEach(k=>sitios.push([`día ${dm(k)}`,JSON.stringify([M[k].label,M[k].st||[]])]));
 sitios.forEach(([sitio,t])=>{
  (objetivo.retiradas||[]).forEach(x=>{if(t.toLowerCase().includes(x.toLowerCase()))E.push(`Texto de ${sitio}: nombra «${x}», que ya no está en el plan`)});
  for(const m of t.matchAll(/objetivo[^.;"\]]{0,40}?(?<![\d:])([12]:[0-5]\d)(?![\d:])/gi))
   if(m[1]!==objetivo.media)E.push(`Texto de ${sitio}: objetivo ${m[1]} y el vigente es ${objetivo.media}`)});
 return [...new Set(E)]}
// ¿Día de entrenamiento con el club? Se marca en lila en el calendario (spec 0062)
const esClub=p=>!!p&&/\bclub\b/i.test(p.label||'');
// Carreras de cada día (para el calendario mensual)
function carrerasPorDia(){const act={};D.filter(r=>RUN(r.type)).forEach(r=>{const k=dayKey(r.startTimeLocal);(act[k]=act[k]||[]).push(r)});return act}
// ¿La ficha del día lleva la tabla km a km? (solo la carrera de Zara)
const kmAKm=p=>p.t==='r'&&p.label.includes('Zara');
// Cumplimiento semanal: km previstos frente a hechos, sesión clave, larga, carrera y días del plan con entreno.
// q: true/false/null (sesión clave corrida o no); l: {estado 'ok'|'warn'|'ko', mx, km}; rc: {ok, dur}; col: 'ok'|'warn'|'bad'
function cumplimientoDatos(today){
 const M=dayPlan(),byDay={},A={};D.forEach(r=>{(byDay[dayKey(r.startTimeLocal)]=byDay[dayKey(r.startTimeLocal)]||[]).push(r)});
 D.filter(r=>RUN(r.type)).forEach(r=>{const w=wkOf(r.startTimeLocal);A[w]=(A[w]||0)+(r.distance||0)/1000});
 return PL.weeks.filter(w=>w.lunes<=today).reverse().map(w=>{
  const ds=[...Array(7)].map((_,i)=>{const x=new Date(w.lunes+'T00:00');x.setDate(x.getDate()+i);return iso(x)});
  const live=ds[6]>=today,pk=w.km;let plan=0,done=0,q=null,l=null,rc=null;
  ds.forEach(k=>{const p=M[k];if(!p)return;const acts=byDay[k]||[],runs=acts.filter(r=>RUN(r.type));
   const past=k<today||acts.length;
   if(!['rest','x'].includes(p.t)&&past){plan++;if(acts.length)done++}
   if(p.t==='q'&&past)q=!!runs.length;
   if(p.t==='l'&&past){const mx=Math.max(0,...runs.map(r=>r.distance/1000));l={estado:mx>=p.km*.85?'ok':mx?'warn':'ko',mx,km:p.km}}
   if(p.t==='r'&&past){const r=runs.sort((a,b)=>b.distance-a.distance)[0];rc=r?{ok:true,dur:r.duration}:{ok:false,dur:0}}});
  const ak=A[w.lunes]||0,pct=pk?Math.round(ak/pk*100):0;
  return {n:w.n,lunes:w.lunes,fase:w.fase,live,ak,pk,pct,col:pct>=90?'ok':pct>=70?'warn':'bad',q,l,rc,plan,done}})}

function actualizarTextosPlan(){
 TX=PL.textos;TS=TX.sesiones;TF=TX.frases;
 OBJ=TX.objetivo;BLOQUES=TX.bloques||[];
 FASES_PLAN=BLOQUES.map(b=>[diaMes(b.desde)+' – '+diaMes(b.hasta),b.nombre,b.texto]);
 OBJETIVO_PLAN=OBJ.texto;
 SEMANA_TIPO=TX.semana_tipo+' Pulsa cualquier día del calendario para ver qué hacer y qué comer.';
 MESES_PLAN=[PL.weeks[0].lunes.slice(0,7),finSemana(PL.weeks.at(-1).lunes).slice(0,7)];
}
