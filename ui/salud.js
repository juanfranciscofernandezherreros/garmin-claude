/* Cálculos de salud de la sección Hoy (spec 0034): recuperación («¿entreno como está previsto?» y «Cómo estás»)
   pasos y calorías y última sincronización. Fuente única para el dashboard y la app nativa: devuelven datos, no HTML.
   generar_dashboard.py lo incrusta donde estaban (marca de salud) y ui/exportar_app.js lo ejecuta con Node.
   Necesita PL e iso() globales. No uses el DOM aquí. */
const HV={BALANCED:'equilibrada',UNBALANCED:'desequilibrada',LOW:'baja',POOR:'muy baja'};
const avgK=(a,k)=>{const v=a.map(r=>r[k]).filter(x=>x!=null);return v.length?v.reduce((x,y)=>x+y,0)/v.length:null};
// Diferencia con la media de 7 días, redondeada a una décima: null si falta un dato; bueno = mejor que la media
function difMedia(v,ref,goodUp){if(v==null||ref==null)return null;const d=Math.round((v-ref)*10)/10;return {d,bueno:goodUp?d>0:d<0}}
// hoy: 'AAAA-MM-DD' (la app usa el día de la generación); sin él, el día del navegador
// «a, b y c»
const enLista=a=>a.length>1?a.slice(0,-1).join(', ')+' y '+a.at(-1):a.join('');
// Las señales solo cuentan si son de hoy (spec 0052). Sueño y VFC llevan la fecha del día en que te despiertas.
// «fresca» dice si el dato es de hoy: si no, se pinta su fecha
function recuperacionDatos(hoy){
 const H=PL.health||[];if(!H.length)return null;
 const ahora=hoy?new Date(hoy+'T12:00'):new Date();
 const today=iso(ahora),ayer=iso(new Date(ahora.getTime()-864e5));
 const ultima=f=>[...H].reverse().find(r=>r.fecha<=today&&f(r));
 const y=H.find(r=>r.fecha===ayer);
 const lastS=ultima(r=>r.sueno_h!=null),lastV=ultima(r=>r.vfc!=null),lastP=ultima(r=>!!r.fc_reposo),lastB=ultima(r=>(r.bb_despertar??r.bb_max)!=null);
 const fresh=r=>!!(r&&r.fecha===today);
 const antes=r=>H.filter(x=>x.fecha<r.fecha).slice(-7);
 const rhr7=lastP?avgK(antes(lastP),'fc_reposo'):null,sl7=avgK(H.filter(r=>r.sueno_h!=null).slice(-8,-1),'sueno_h');
 const hay={'sueño':fresh(lastS),'VFC':fresh(lastV),'pulso en reposo':fresh(lastP),'Body Battery al despertar':fresh(lastB)&&lastB.bb_despertar!=null};
 const faltan=Object.keys(hay).filter(k=>!hay[k]),sinDatos=faltan.length===Object.keys(hay).length;
 // Señales de que conviene rebajar
 const sig=[];
 if(hay['sueño']){if(lastS.sueno_pts!=null&&lastS.sueno_pts<60)sig.push(`sueño flojo (${lastS.sueno_pts}/100)`);else if(lastS.sueno_h<6)sig.push('menos de 6 h de sueño')}
 if(hay['VFC']&&lastV.vfc_baja&&lastV.vfc<lastV.vfc_baja)sig.push('VFC por debajo de tu rango');
 if(hay['pulso en reposo']&&rhr7&&lastP.fc_reposo>=rhr7+4)sig.push(`pulso en reposo alto (+${Math.round(lastP.fc_reposo-rhr7)} ppm)`);
 if(hay['Body Battery al despertar']&&lastB.bb_despertar<50)sig.push(`Body Battery bajo al despertar (${lastB.bb_despertar})`);
 const lvl=sinDatos?-1:Math.min(2,sig.length);
 const L=sinDatos?['neutral','Sin datos de hoy','Todavía no hay sueño, VFC, pulso en reposo ni Body Battery de hoy: sincroniza el reloj y después Garmin.']:
  [['ok','Adelante con lo previsto','Las señales de recuperación están bien.'],['warn','Hazlo, pero sin apretar','Una señal en contra: haz la sesión controlando el esfuerzo.'],['bad','Rebaja: suave o descanso','Varias señales en contra: cambia la sesión por algo suave o descansa.']][lvl];
 return {nivel:lvl,estado:L[0],titulo:L[1],texto:L[2],motivos:sig,
  faltan:!sinDatos&&faltan.length?`Faltan datos de hoy: ${enLista(faltan)}. La valoración solo usa el resto.`:null,
  sueno:lastS?{fecha:lastS.fecha,fresca:fresh(lastS),h:lastS.sueno_h,pts:lastS.sueno_pts??null,profundo_h:lastS.profundo_h??null,rem_h:lastS.rem_h??null,
   dif:fresh(lastS)?difMedia(lastS.sueno_h,sl7,true):null}:null,
  vfc:lastV?{fecha:lastV.fecha,fresca:fresh(lastV),ms:lastV.vfc,estado:HV[lastV.vfc_estado]||'sin estado',baja:lastV.vfc_baja||null,alta:lastV.vfc_alta||null,media7:lastV.vfc_7d||null}:null,
  pulso:lastP?{fecha:lastP.fecha,fresca:fresh(lastP),ppm:lastP.fc_reposo,media7:rhr7||null,dif:fresh(lastP)?difMedia(lastP.fc_reposo,rhr7,false):null}:null,
  bb:{fecha:lastB?lastB.fecha:null,fresca:fresh(lastB),valor:lastB?(lastB.bb_despertar??lastB.bb_max):null,despertar:!!lastB&&lastB.bb_despertar!=null,min:lastB?lastB.bb_min??null:null,estresAyer:y&&y.estres!=null?y.estres:null}}}
// Última sincronización con Garmin (spec 0052). PL.sync: 'AAAA-MM-DDTHH:MM' en hora local, o null
function sincronizacionDatos(hoy){
 const today=hoy||iso(new Date()),s=PL.sync;
 if(!s)return {texto:'No hay ninguna sincronización con Garmin registrada.',aviso:null};
 const dia=`${s.slice(8,10)}/${s.slice(5,7)}`,hayHoy=(PL.stats||[]).some(r=>r.fecha===today);
 return {texto:`Última sincronización con Garmin: ${dia} a las ${s.slice(11,16)}`,
  aviso:s.slice(0,10)!==today?'No es de hoy: sincroniza para ver los datos al día.':
   hayHoy?null:'Aún no hay datos de hoy en Garmin: sincroniza el reloj y después Garmin.'}}
// Pasos y calorías del último día con datos, medias de 7 días y días con objetivo en 30
function pasosDatos(hoy){
 const S=PL.stats||[];if(!S.length)return null;
 const esHoy=S.at(-1).fecha===(hoy||iso(new Date()));
 const t=S.at(-1),last=S.slice(-30),l7=S.slice(-8,-1);
 const avg=(a,i)=>Math.round(a.reduce((x,r)=>x+r[i],0)/(a.length||1));
 return {fecha:t.fecha,textoKcal:esHoy?'kcal quemadas hoy':'kcal quemadas ese día',enCurso:esHoy?'el día aún no ha terminado':null,pasos:t.pasos,objetivo:t.objetivo,kcal:t.kcal,kcal_activas:t.kcal_activas,pct:Math.min(100,t.pasos/t.objetivo*100),
  pasos7:avg(l7,'pasos'),kcal7:avg(l7,'kcal'),diasObjetivo:last.filter(r=>r.pasos>=r.objetivo).length,dias:last.length}}
