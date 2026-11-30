/* Pestaña Artículos (spec 0065): prepara el contenido de textos.articulos. Sin DOM.
   Necesita PL, dayPlan() e iso(). */
// Del más reciente al más antiguo; a igual fecha, en el orden del plan
const articulos=()=>[...(PL.textos.articulos||[])].sort((a,b)=>b.fecha.localeCompare(a.fecha));
// Los días del calendario cuyo título encaja con «buscar»: así las fechas de un artículo siguen al plan
function diasQueEncajan(buscar,desde,M){
 const re=new RegExp(buscar,'i');
 return Object.keys(M).filter(k=>(!desde||k>=desde)&&re.test(M[k].label)).sort().map(fecha=>({fecha,label:M[fecha].label}))}
// El artículo con los bloques «fechas» ya resueltos; null si no existe
function articuloVista(id){
 const a=articulos().find(x=>x.id===id);if(!a)return null;
 const M=dayPlan();
 return {...a,bloques:a.bloques.map(b=>b.tipo==='fechas'?{...b,dias:diasQueEncajan(b.buscar,b.desde,M)}:b)}}
