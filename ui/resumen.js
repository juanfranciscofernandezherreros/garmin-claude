/* Cálculos de la sección Resumen (spec 0034). Fuente única para el dashboard y la app nativa: devuelven datos, no HTML.
   generar_dashboard.py lo incrusta antes de renderRs() y ui/exportar_app.js lo ejecuta con Node. Sin DOM. */
// Barras del volumen semanal (PL.coach.vol = [[lunes, real km|null, plan km|null], …]).
// Semana en curso: se pinta el plan en gris claro hasta que lo hecho lo supere.
// tipo: 'real' (lo hecho), 'plan' (semana futura) o 'curso' (semana en curso, aún por debajo del plan)
function volBarras(vol){
 const ci=vol.findIndex(v=>v[1]==null)-1,useP=(v,i)=>v[1]==null||(i===ci&&v[2]!=null&&v[1]<v[2]);
 return vol.map((v,i)=>({lunes:v[0],real:v[1],plan:v[2],valor:useP(v,i)?(v[2]??0):v[1],tipo:i===ci&&useP(v,i)?'curso':v[1]!=null?'real':'plan'}))}
