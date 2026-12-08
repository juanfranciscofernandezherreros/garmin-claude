/* Vistas calculadas por el backend (spec 0089, T058): la página las busca y las pinta, no calcula nada. Solo decide,
   con la fecha del dispositivo, cuál enseña. */
let VISTAS,DIAS;
function ponerVistas(v){VISTAS=v;DIAS=Object.fromEntries(v.agenda.map(d=>[d.fecha,d]))}
ponerVistas(JSON.parse(vj.textContent));
// ¿Las vistas son de hoy? Si no, se escribe la fecha en lugar de «hoy» o «anoche»
const vistasDeHoy=()=>VISTAS.hoy===iso(new Date());
const actividadPorId=id=>D.find(r=>r.activityId==id);
// Periodo y tipo elegidos en Actividad, ya calculados
const periodoAct=()=>VISTAS.actividad.periodos.find(p=>p.dias===st.range);
const comboAct=()=>{const p=periodoAct();return p.combos[st.type]||p.combos.all};
// La comida de un día: la de hoy dice «Hoy sin déficit»
const comidaDe=(fecha,hoy)=>fecha===hoy&&VISTAS.hoy===hoy?VISTAS.comidaHoy:VISTAS.calendarioComidas?.dias[fecha]?.comida||null;
/* Presentación: fechas escritas y búsqueda por texto */
const mayuscula=t=>t[0].toUpperCase()+t.slice(1);
const diaLargo=k=>mayuscula(new Date(k+'T00:00').toLocaleDateString('es',{weekday:'long',day:'numeric',month:'long'}));
const diaCorto=k=>mayuscula(new Date(k+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric'}));
function buscarActividades(L,q,nombreTipo){q=q.toLowerCase();return q?L.filter(r=>((r.activityName||'')+nombreTipo(r.type)+(r.locationName||'')).toLowerCase().includes(q)):L}
