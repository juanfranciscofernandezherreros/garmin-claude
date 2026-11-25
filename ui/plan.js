/* Lógica del plan (spec 0033): qué toca cada día y qué hacer. Fuente única para el dashboard y la app nativa.
   build_dashboard.py lo incrusta en el HTML (donde estaba) y ui/exportar_app.js lo ejecuta con Node para android/.
   Necesita las variables globales PL e iso(). No uses el DOM aquí: Node no lo tiene. */
/* ---------- qué hacer cada día ---------- */
// Textos de las sesiones: plan.json → textos (spec 0013). Aquí solo se decide cuál toca; comprobar.py valida que existan las claves de TS que se usan
const TX=PL.textos,TS=TX.sesiones,TF=TX.frases;
// Plantillas (spec 0019): {hueco} se rellena con el valor dado; un hueco sin valor se deja tal cual para que se vea
const FR=(f,v={})=>f.replace(/\{(\w+)\}/g,(m,k)=>k in v?String(v[k]):m),TPL=(ps,v={})=>ps.map(([a,b])=>[a,FR(b,v)]);
const COL={end:'#f43f5e',gym:'#a855f7',rest:'#94a3b8',str:'#8b5cf6',hx:'#eab308',q:'#f97316',e:'#14b8a6',l:'#6366f1',r:'#ef4444',px:'#ec4899',bk:'#22c55e',x:'#0ea5e9'};
const ICO={end:'🫀',gym:'💪',rest:'',str:'🏋️',hx:'🔥',q:'⚡',e:'🏃',l:'🛣️',r:'🏁',px:'🧘',bk:'🚴',x:'🥾'};
function steps(p,wk){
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
  if(p.fv==='soft')return TPL(TS.hx_soft,{porque:p.w===8?TF.hx_soft_descarga:TF.hx_soft_carrera});
  return TPL(TS.hx_full,{clase:p.label.includes('DIF')?FR(TF.hx_full_dif,{clase:p.label.replace('Funcional DIF: ','Clase DIF: ')}):TF.hx_full})}
 if(p.t==='str')return [...TX.fuerza_casa.map(x=>light?[x[0],x[1].replace(/^3x/,'2x')]:x),...TPL(TS.str_semana,{cuestas:hill})];
 if(p.t==='r'){const k=Object.keys(TX.carreras).find(k=>p.label.includes(k));return TX.carreras[k]||TPL(TS.r_otra,{label:p.label})}
 return TS.descanso}

/* ---------- semana tipo y sesiones por fecha ---------- */
function dayPlan(){
 const M={},races={};PL.races.forEach(r=>races[r.fecha]=r);
 PL.weeks.forEach(w=>{const {n,lunes:s,fase:ph,km,larga:lg,clave:key,cuestas:hill,carrera:race}=w,d0=new Date(s+'T00:00');
  const day=i=>{const x=new Date(d0);x.setDate(x.getDate()+i);return iso(x)};
  // Semana tipo: Lun funcional · Mar rodaje · Mié calidad · Jue descanso · Vie Pilates · Sáb larga (o cycling) · Dom libre (o carrera)
  const rc=races[day(6)]||null,rkm=rc?parseFloat(rc.distancia.replace(',','.'))||0:0,bike=[1,4,8,20].includes(n);
  const rest=Math.max(0,km-(rc?rkm+3:lg)),a=Math.round(rest*.45),b=Math.round(rest)-a;
  const set=(i,o)=>{M[day(i)]={...o,w:n}};
  // Funcional: 2 clases fuertes por semana (lunes completo, jueves fuerza). Suave en carrera/descarga; nada tras carrera
  set(0,[1,4,13,16].includes(n)?{t:'rest',label:'Descanso / movilidad (vienes de carrera)'}:[17,18,19].includes(n)?{t:'hx',label:'Funcional: solo tren superior y core',km:0,fv:'up'}:[0,20,21].includes(n)?{t:'rest',label:'Descanso'}:[3,8,12,15].includes(n)?{t:'hx',label:'Funcional suave',km:0,fv:'soft'}:{t:'hx',label:'Funcional: clase completa',km:0,fv:'full'});
  set(1,{t:'e',label:'Rodaje fácil + rectas',km:a});
  // Desde diciembre, la sesión del miércoles la publica el club cada mes
  set(2,n>=2?{t:'q',label:'Club: pendiente 🔒',km:0,locked:1}:{t:'q',label:key.replace(/^Mié:\s*/,''),km:b});
  // Jueves: funcional de fuerza (rutina A/B si no hay clase). Ligero en semanas de carrera y descarga; nada tras la media
  set(3,[0,3,12,15,19].includes(n)?{t:'rest',label:'Descanso (semana de carrera)'}:[1,4,8,13,20,21].includes(n)?{t:'rest',label:'Descanso (semana de recuperación)'}:[17,18].includes(n)?{t:'gym',label:'Funcional: solo tren superior y core',km:0,v:'L'}:{t:'gym',label:'Funcional de fuerza',km:0,v:n%2?'A':'B',lite:n===16});
  set(4,{t:'px',label:'Pilates',km:0});
  set(5,rc?{t:'e',label:'Activación: rodaje corto + rectas',km:3}:bike?{t:'bk',label:'DIF, Pilates o cycling suave',km:0}:lg?{t:'l',label:'Tirada larga',km:lg}:{t:'rest',label:'Descanso'});
  // Domingo: carrera, descanso total en semanas de más carga, o actividad libre suave
  set(6,rc?{t:'r',label:rc.nombre,km:rkm}:[9,10,11,14,16,17].includes(n)?{t:'rest',label:'Descanso total (semana de carga)'}:{t:'x',label:'Libre: senderismo, bici o descanso',km:0});
 });
 // Sesiones concretas por fecha (plan.json → dias). Van después de la semana tipo para sustituirla; «nota» no se muestra
 Object.entries(PL.dias||{}).forEach(([k,v])=>{const {nota,...d}=v;M[k]=d});
 return M}

/* ---------- alimentación de cada día ---------- */
const NUT={hard:['Duro','#f97316',[2400,2500],[300,330]],mid:['Medio','#eab308',[2100,2100],[240,240]],easy:['Suave','#14b8a6',[1800,1900],[180,180]]};
const RACEWK=[0,3,12,15,19,21];
function nutDay(k,p){if(!p)return null;const type=['q','l','r'].includes(p.t)?'hard':['hx','e','str','bk','gym','end'].includes(p.t)?'mid':'easy';
 const why=k<'2026-11-23'?'empiezas el 23/11':RACEWK.includes(p.w)?'semana de carrera':(k>='2026-12-24'&&k<='2027-01-01')?'Navidad: mantener':'';
 const n=NUT[type],add=why?300:0,r=a=>a[0]===a[1]?'~'+a[0]:a[0]+'–'+a[1];
 return {type,name:n[0],col:n[1],kcalN:(n[2][0]+n[2][1])/2+add,kcal:r(n[2].map(x=>x+add)),hc:r(n[3].map(x=>x+(add?75:0)))+' g',why}}
