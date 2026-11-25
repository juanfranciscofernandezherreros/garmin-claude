/* Cálculos de la sección Forma (spec 0034). Fuente única para el dashboard y la app nativa: devuelven datos, no HTML.
   build_dashboard.py lo incrusta antes de ltCard() y ui/exportar_app.js lo ejecuta con Node.
   Necesita PL, D (actividades), RUN() e iso() globales. Sin DOM. */
const LTS=[['Ritmo','velocidad','#f97316',1],['FC','fc','#ef4444',2],['Potencia','potencia','#8b5cf6',3]];
function ltPts(k){return (PL.lt||[]).filter(r=>r[k]!=null)}
// El registro más reciente con fecha de hace n días o antes (o el primero)
const ago=(A,n)=>{const k=iso(new Date(Date.now()-n*864e5));return [...A].reverse().find(r=>r.fecha<=k)||A[0]};
// Umbral de lactato: una entrada por métrica con su último valor, cambios y serie.
// mejor: 'menos' (ritmo: bajar s/km es mejor), 'mas' (potencia) o null (FC: ni mejor ni peor)
function umbralDatos(){
 const L=PL.lt||[];if(!L.length)return null;
 const peso=(PL.weight.series.at(-1)||{}).kg||PL.weight.profile;
 const kpis=LTS.map(([n,k,c,i])=>{const P=ltPts(k);if(!P.length)return null;const a=P.at(-1),b=P.at(-2),f=P[0];
  // diferencia: en ritmo, segundos por km (negativo = más rápido = mejor)
  const dif=(x,y)=>i===1?Math.round(1000/x.velocidad-1000/y.velocidad):x[k]-y[k];
  return {nombre:n,clave:k,color:c,i,ultimo:a,anterior:b?{v:dif(a,b),fecha:b.fecha}:null,inicio:P.length>1?{v:dif(a,f),fecha:f.fecha}:null,
   mejor:i===1?'menos':i===3?'mas':null,serie:P.map(r=>({fecha:r.fecha,y:i===1?1000/r.velocidad/60:r[k]}))}}).filter(Boolean);
 return {fecha:L.at(-1).fecha,mediciones:L.length,peso,kpis}}
// VO2 máx.: último valor y cambio en 3 meses y en un año (redondeado a una décima)
function vo2Datos(){
 const V=PL.vo2||[];if(!V.length)return null;const a=V.at(-1),b=ago(V,90),f=V[0];
 const ch=x=>({d:Math.round((a.valor-x.valor)*10)/10,fecha:x.fecha});
 return {valor:a.valor,fecha:a.fecha,tresMeses:ch(b),unAnyo:ch(f),serie:V.map(r=>({fecha:r.fecha,valor:r.valor}))}}
// Predicción de carrera: tiempo de cada distancia y diferencia (s) con hace 3 meses y hace un año (null si no hay)
const DS=[['5K','t5k',5000],['10K','t10k',10000],['Media','media',21097.5],['Maratón','maraton',42195]];
function predDatos(){
 const P=PL.pred||[];if(!P.length)return null;const a=P.at(-1),b=ago(P,90),f=P[0];
 const ch=(x,k)=>(!x||x===a||!x[k])?null:a[k]-x[k];
 return {fecha:a.fecha,filas:DS.map(([n,k,m])=>({nombre:n,clave:k,metros:m,t:a[k]||null,tresMeses:ch(b,k),unAnyo:ch(f,k)})),
  serie:P.map(r=>({fecha:r.fecha,media:r.media}))}}
// Carreras con distancia: base de las series y de las marcas
const carrerasConDistancia=()=>D.filter(r=>RUN(r.type)&&r.distance>0);
// Ritmo (min/km), FC media y eficiencia (metros por latido) de cada carrera, de la más antigua a la más reciente, con media móvil de 5
function carrerasSeries(){
 const rr=[...carrerasConDistancia()].reverse().filter(r=>r.averageSpeed>0),ma=(a,i)=>{const w=a.slice(Math.max(0,i-4),i+1).filter(x=>x!=null);return w.length?w.reduce((x,y)=>x+y,0)/w.length:null};
 const pv=rr.map(r=>1000/r.averageSpeed/60),ef=rr.map(r=>r.averageHR?r.averageSpeed*60/r.averageHR:null);
 return {inicio:rr.map(r=>r.startTimeLocal),ritmo:pv,ritmoMedia:pv.map((_,i)=>ma(pv,i)),fc:rr.map(r=>r.averageHR),ef,efMedia:ef.map((_,i)=>ma(ef,i))}}
// Mejores marcas: las 10 mejores de cada distancia (≈ = estimado proporcional en una carrera hasta un 8 % más larga) y los récords
function marcasDatos(){
 const runs=carrerasConDistancia();
 const longest=runs.reduce((m,r)=>r.distance>(m?.distance||0)?r:m,null);
 const best=runs.filter(r=>r.distance>=5000).reduce((m,r)=>r.averageSpeed>(m?.averageSpeed||0)?r:m,null);
 const mxBy=k=>D.reduce((a,r)=>(r[k]||0)>(a?.[k]||0)?r:a,null);
 const PB=[['1 km',1000,0],['1 milla',1609,1],['5 km',5000,2],['10 km',10000],['15 km',15000],['Media maratón',21097],['Maratón',42195]].map(([n,m,i])=>{
  const L=[];runs.forEach(r=>{let t=null,ap=false;
   if(i!==undefined&&r.fs[i])t=r.fs[i];
   else if(i===undefined&&r.distance>=m&&r.distance<=m*1.08){t=r.duration*m/r.distance;ap=r.distance>m*1.002}
   if(t)L.push({t,r,ap})});
  L.sort((a,b)=>a.t-b.t);return[n,m,L.slice(0,10)]}).filter(x=>x[2].length);
 return {marcas:PB,longest,best,me:mxBy('elevationGain'),mc:mxBy('calories'),mv:mxBy('vO2MaxValue')}}
// Color del sueño según la puntuación (mismos umbrales que la leyenda: ≥ 80 bueno, 60–79 regular, < 60 flojo)
const nivelSueno=s=>s==null?'neutral':s>=80?'ok':s>=60?'warn':'bad';
