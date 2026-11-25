/* Cálculos de salud de la sección Hoy (spec 0034): recuperación («¿entreno como está previsto?» y «Cómo estás»)
   y pasos y calorías. Fuente única para el dashboard y la app nativa: devuelven datos, no HTML.
   build_dashboard.py lo incrusta donde estaban (marca de salud) y ui/exportar_app.js lo ejecuta con Node.
   Necesita PL e iso() globales. No uses el DOM aquí. */
const HV={BALANCED:'equilibrada',UNBALANCED:'desequilibrada',LOW:'baja',POOR:'muy baja'};
const avgK=(a,k)=>{const v=a.map(r=>r[k]).filter(x=>x!=null);return v.length?v.reduce((x,y)=>x+y,0)/v.length:null};
// Diferencia con la media de 7 días, redondeada a una décima: null si falta un dato; bueno = mejor que la media
function difMedia(v,ref,goodUp){if(v==null||ref==null)return null;const d=Math.round((v-ref)*10)/10;return {d,bueno:goodUp?d>0:d<0}}
// hoy: 'AAAA-MM-DD' (la app usa el día de la generación); sin él, el día del navegador
function recuperacionDatos(hoy){
 const H=PL.health||[];if(!H.length)return null;
 const ahora=hoy?new Date(hoy+'T12:00'):new Date();
 const today=iso(ahora),ayer=iso(new Date(ahora.getTime()-864e5));
 const t=H.find(r=>r.fecha===today)||H.at(-1),y=H.find(r=>r.fecha===ayer);
 const lastS=[...H].reverse().find(r=>r.sueno_h!=null),lastV=[...H].reverse().find(r=>r.vfc!=null);
 const fresh=r=>!!(r&&r.fecha>=ayer);
 const prev7=H.filter(r=>r.fecha<t.fecha).slice(-7),rhr7=avgK(prev7,'fc_reposo'),sl7=avgK(H.filter(r=>r.sueno_h!=null).slice(-8,-1),'sueno_h');
 // Señales de que conviene rebajar
 const sig=[];
 if(fresh(lastS)){if(lastS.sueno_pts!=null&&lastS.sueno_pts<60)sig.push(`sueño flojo (${lastS.sueno_pts}/100)`);else if(lastS.sueno_h<6)sig.push('menos de 6 h de sueño')}
 if(fresh(lastV)&&lastV.vfc_baja&&lastV.vfc<lastV.vfc_baja)sig.push('VFC por debajo de tu rango');
 if(t.fc_reposo&&rhr7&&t.fc_reposo>=rhr7+4)sig.push(`pulso en reposo alto (+${Math.round(t.fc_reposo-rhr7)} ppm)`);
 if(t.bb_despertar!=null&&t.bb_despertar<50)sig.push(`Body Battery bajo al despertar (${t.bb_despertar})`);
 const lvl=Math.min(2,sig.length);
 const L=[['ok','Adelante con lo previsto','Las señales de recuperación están bien.'],['warn','Hazlo, pero sin apretar','Una señal en contra: haz la sesión controlando el esfuerzo.'],['bad','Rebaja: suave o descanso','Varias señales en contra: cambia la sesión por algo suave o descansa.']][lvl];
 return {nivel:lvl,estado:L[0],titulo:L[1],texto:L[2],motivos:sig,sinNoche:!fresh(lastS)&&!fresh(lastV),
  sueno:lastS?{fecha:lastS.fecha,fresca:fresh(lastS),h:lastS.sueno_h,pts:lastS.sueno_pts??null,profundo_h:lastS.profundo_h??null,rem_h:lastS.rem_h??null,
   dif:fresh(lastS)?difMedia(lastS.sueno_h,sl7,true):null}:null,
  vfc:lastV?{fecha:lastV.fecha,fresca:fresh(lastV),ms:lastV.vfc,estado:HV[lastV.vfc_estado]||'sin estado',baja:lastV.vfc_baja||null,alta:lastV.vfc_alta||null,media7:lastV.vfc_7d||null}:null,
  pulso:t.fc_reposo?{ppm:t.fc_reposo,media7:rhr7||null,dif:difMedia(t.fc_reposo,rhr7,false)}:null,
  bb:{valor:t.bb_despertar??t.bb_max??null,despertar:t.bb_despertar!=null,min:t.bb_min??null,estresAyer:y&&y.estres!=null?y.estres:null}}}
// Pasos y calorías del último día con datos, medias de 7 días y días con objetivo en 30
function pasosDatos(){
 const S=PL.stats||[];if(!S.length)return null;
 const t=S.at(-1),last=S.slice(-30),l7=S.slice(-8,-1);
 const avg=(a,i)=>Math.round(a.reduce((x,r)=>x+r[i],0)/(a.length||1));
 return {fecha:t.fecha,pasos:t.pasos,objetivo:t.objetivo,kcal:t.kcal,kcal_activas:t.kcal_activas,pct:Math.min(100,t.pasos/t.objetivo*100),
  pasos7:avg(l7,'pasos'),kcal7:avg(l7,'kcal'),diasObjetivo:last.filter(r=>r.pasos>=r.objetivo).length,dias:last.length}}
