/* Cálculos de la pestaña Peso (spec 0060): mediciones de la báscula (composición corporal).
   Devuelve datos, no HTML. Referencia (spec 0095): ya no se usa en ninguna interfaz; es el oráculo de las pruebas de equivalencia del backend (backend/tests/golden). Necesita PL e iso() globales. Sin DOM.
   PL.bascula: [{fecha, peso, puntuacion, grasa, grasa_perder, agua, visceral, osea, musculo, proteina, basal, edad}],
   de la más antigua a la más nueva; un campo sin medir es null. */
// [clave, nombre, unidad, decimales, mejor]: mejor = 'menos' (bajar es bueno), 'mas' (subir es bueno) o null (neutro)
const CAMPOS_PESO=[
 ['peso','Peso','kg',2,'menos'],
 ['puntuacion','Puntuación corporal','',0,'mas'],
 ['grasa','Grasa corporal','%',1,'menos'],
 ['grasa_perder','Grasa a perder','kg',1,'menos'],
 ['agua','Agua','%',1,'mas'],
 ['visceral','Grasa visceral','',0,'menos'],
 ['osea','Masa ósea','kg',2,'mas'],
 ['musculo','Músculo','kg',2,'mas'],
 ['proteina','Proteína','%',1,'mas'],
 ['basal','Metabolismo basal','kcal',0,null],
 ['edad','Edad corporal','años',0,'menos']];
const SIN_BASCULA='Aún no hay mediciones de la báscula.<br>Dicta los valores en el chat (o usa <code>python backend/app/cli/datos.py bascula AAAA-MM-DD peso=… grasa=…</code>) y regenera el dashboard.';
// El primer lunes desde una fecha (ella misma si es lunes)
function proximoLunes(dia){const d=new Date(dia+'T00:00');d.setDate(d.getDate()+((8-d.getDay())%7));return iso(d)}
// Próxima revisión: el primer lunes después de la última medición, y nunca antes de hoy
function proximaRevision(hoy,ultima){if(!ultima)return proximoLunes(hoy);const d=new Date(ultima+'T00:00');d.setDate(d.getDate()+1);const s=iso(d);return proximoLunes(s>hoy?s:hoy)}
function basculaDatos(hoy){
 const M=(PL.bascula||[]).filter(m=>m&&m.fecha);
 if(!M.length)return {vacio:true,aviso:SIN_BASCULA,proxima:proximaRevision(hoy)};
 const u=M.at(-1),ant=(k)=>[...M.slice(0,-1)].reverse().find(m=>m[k]!=null);
 const r=(v,d)=>Math.round(v*10**d)/10**d;
 const campos=CAMPOS_PESO.filter(([k])=>u[k]!=null).map(([k,nombre,unidad,dec,mejor])=>{
  const a=ant(k),dif=a?r(u[k]-a[k],dec):null;
  // estado: 'ok' si mejora, 'bad' si empeora, null si igual, neutro o sin anterior
  const estado=!dif||!mejor?null:(mejor==='menos'?dif<0:dif>0)?'ok':'bad';
  return {clave:k,nombre,unidad,dec,valor:u[k],dif,desde:a?a.fecha:null,estado}});
 const serie=k=>M.filter(m=>m[k]!=null).map(m=>({fecha:m.fecha,y:m[k]}));
 return {vacio:false,fecha:u.fecha,mediciones:M.length,campos,proxima:proximaRevision(hoy,u.fecha),
  series:{peso:serie('peso'),musculo:serie('musculo'),grasa:serie('grasa'),agua:serie('agua')},
  columnas:CAMPOS_PESO.map(([k,n,un,dec])=>({clave:k,nombre:n,unidad:un,dec})),
  historial:[...M].reverse()}}
