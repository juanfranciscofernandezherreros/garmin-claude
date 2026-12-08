/* Cálculos de la sección Actividad (spec 0034). Fuente única para el dashboard y la app nativa: devuelven datos, no HTML.
   generar_dashboard.py lo incrusta antes de renderLs() y ui/exportar_app.js lo ejecuta con Node para cada periodo y tipo.
   Necesita D (actividades), RUN(), iso() y wkOf() globales. Sin DOM. Solo funciones: se puede llamar desde cualquier punto. */
// Fecha de corte de un periodo en días (0 = todo)
function cortePeriodo(dias){return dias?iso(new Date(Date.now()-dias*864e5)):''}
// Actividades del periodo y del tipo ('all' = todos)
function filtrarActividades(dias,tipo){const c=cortePeriodo(dias);return D.filter(r=>(tipo==='all'||r.type===tipo)&&r.startTimeLocal.slice(0,10)>=c)}
// Botones de tipo del periodo: total y [tipo, número] de más a menos
function tiposPeriodo(dias){const c=cortePeriodo(dias),base=D.filter(r=>r.startTimeLocal.slice(0,10)>=c),n={};base.forEach(r=>n[r.type]=(n[r.type]||0)+1);
 return {total:base.length,tipos:Object.entries(n).sort((a,b)=>b[1]-a[1])}}
// Totales de la cabecera: sesiones, días activos, km, horas, kcal y ritmo medio de carrera (rk m en rt s)
function totalesActividades(R0){const runs=R0.filter(r=>RUN(r.type)&&r.distance>0);
 return {n:R0.length,dias:new Set(R0.map(r=>r.startTimeLocal.slice(0,10))).size,km:R0.reduce((a,r)=>a+(r.distance||0),0)/1000,horas:R0.reduce((a,r)=>a+(r.duration||0),0)/3600,
  kcal:R0.reduce((a,r)=>a+(r.calories||0),0),rk:runs.reduce((a,r)=>a+r.distance,0),rt:runs.reduce((a,r)=>a+r.duration,0),carreras:runs.length}}
// Volumen por semana (lunes) en km, horas o sesiones: [[lunes, valor], …] ordenado
function volumenSemanalAct(R0,met){const W={};R0.forEach(r=>{const w=wkOf(r.startTimeLocal);W[w]=(W[w]||0)+(met=='km'?(r.distance||0)/1000:met=='h'?(r.duration||0)/3600:1)});return Object.entries(W).sort()}
// Tiempo por tipo, de más a menos, con su porcentaje
function porTipoAct(R0){const C={};R0.forEach(r=>C[r.type]=(C[r.type]||0)+(r.duration||0));
 const ce=Object.entries(C).sort((a,b)=>b[1]-a[1]),tot=ce.reduce((a,c)=>a+c[1],0)||1;return ce.map(([t,v])=>({tipo:t,seg:v,pct:v/tot*100}))}
// Calendario: minutos de actividad por día y primer lunes que se pinta
function calendarioAct(R0,dias){const mp={};R0.forEach(r=>{const k=r.startTimeLocal.slice(0,10);mp[k]=(mp[k]||0)+(r.duration||0)/60});
 const all=D.map(r=>r.startTimeLocal.slice(0,10)).sort(),a0=new Date((dias?cortePeriodo(dias):all[0])+'T00:00');
 a0.setDate(a0.getDate()-((a0.getDay()+6)%7));return {desde:a0,minutos:mp}}
// Intensidad del color de un día del calendario según los minutos (0 = descanso)
function opacidadCal(m){return m?Math.min(1,.25+m/90*.75):0}
// Orden de la lista: más recientes, mayor distancia, mayor duración o más calorías
function ordenarActividades(L,orden){const so={date:(a,b)=>b.startTimeLocal.localeCompare(a.startTimeLocal),dist:(a,b)=>(b.distance||0)-(a.distance||0),dur:(a,b)=>(b.duration||0)-(a.duration||0),cal:(a,b)=>(b.calories||0)-(a.calories||0)};
 return [...L].sort(so[orden])}
// Búsqueda por nombre, tipo o lugar (nombreTipo: el nombre en español del tipo)
function buscarActividades(L,q,nombreTipo){q=q.toLowerCase();return q?L.filter(r=>((r.activityName||'')+nombreTipo(r.type)+(r.locationName||'')).toLowerCase().includes(q)):L}
// Datos de la cabecera del detalle, en orden y solo los que se enseñan: [clave, valor]
function kpisActividad(r){const run=RUN(r.type);
 return [['dist',r.distance>0,r.distance],['tiempo',true,r.duration],['ritmo',run,r.averageSpeed],['fc',!!r.averageHR,[r.averageHR,r.maxHR]],['kcal',!!Math.round(r.calories||0),r.calories],
  ['desnivel',r.elevationGain>0,r.elevationGain],['efecto',!!r.aerobicTrainingEffect,r.aerobicTrainingEffect],['carga',!!Math.round(r.activityTrainingLoad||0),r.activityTrainingLoad],['vo2',!!r.vO2MaxValue,r.vO2MaxValue],
  // técnica de carrera (spec 0055): cm, ms, cm y %
  ['zancada',r.avgStrideLength>0,r.avgStrideLength],['contacto',r.avgGroundContactTime>0,r.avgGroundContactTime],['oscilacion',r.avgVerticalOscillation>0,r.avgVerticalOscillation],['relacion',r.avgVerticalRatio>0,r.avgVerticalRatio]]
  .filter(x=>x[1]).map(x=>[x[0],x[2]])}
// Serie de ritmo del detalle: sin los puntos de casi parado (< 0,8 m/s)
function ritmoDetalle(sp){return sp.map(v=>v>0.8?v:null)}
