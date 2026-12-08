/* Sección Nutrición (spec 0034) y comida del día en Hoy (spec 0053): cálculos y textos, ya formateados. Fuente única para el dashboard y la app nativa.
   generar_dashboard.py lo incrusta antes de renderNu() y ui/exportar_app.js lo ejecuta con Node.
   Necesita PL, dayPlan(), nutDay(), NUT y ui/formato.js. Sin DOM. */
// La meta de peso viene del plan (textos.objetivo, spec 0063)
let META_NUT=PL.textos.objetivo.peso_kg,META_TXT=fR(META_NUT),LIMITE_NUT=Math.ceil(META_NUT);
const diaCortoNut=k=>k.slice(8,10)+'/'+k.slice(5,7);
const periodosNut=()=>(PL.textos.sin_deficit||[]).map(s=>`del ${diaCortoNut(s.desde)} al ${diaCortoNut(s.hasta)}`).join(' y ');
// Tabla «Calorías por tipo de día»: tipo y cuándo toca
const CUANDO_NUT=[['hard','Series o umbral, tirada larga y carrera'],['mid','Rodajes, activaciones, funcional, fuerza y cycling'],['easy','Pilates, descanso, días libres y los jueves (salvo series, tirada larga o carrera)']];
let NOTA_GASTO_NUT=`Cálculo: (gasto − lo que comes) ÷ 7700 kcal por kg, desde el primer día con déficit. Sin déficit en semanas de carrera ni en los periodos marcados en el plan. Al llegar a ${META_TXT} kg pasas a comer para mantener. Es una estimación: el peso real dirá si hay que ajustar.`;
let NOTA_TIPOS_NUT=`Sin déficit: semanas de carrera y ${periodosNut()||'ningún otro periodo'}. Media semanal con déficit: ~2100 kcal frente a un gasto estimado de ~2400.`;
const SIN_PESO_NUT='Aún no hay pesajes en Garmin.<br>Regístralos en Garmin Connect (o con una báscula conectada) y la gráfica aparecerá tras la sincronización diaria.';
// Un menú de ejemplo por tipo de día (spec 0053). Las cantidades son orientativas: no están calculadas para cuadrar
const MENUS_NUT={hard:['Ejemplo · día duro',[['Desayuno','80 g de avena con leche, un plátano y 2 huevos revueltos'],['Media mañana','Una fruta y un yogur natural, o una tostada pequeña con pavo'],['Comida','120 g de arroz (en crudo), 180 g de pollo o pescado, ensalada con 1 cucharada de aceite'],['Antes','1–2 h antes de entrenar: una tostada con miel o una fruta'],['Después','Yogur griego o skyr con fruta y un puñado de cereales'],['Cena','250 g de patata o boniato, 150 g de salmón o ternera magra, verduras']]],
 mid:['Ejemplo · día medio',[['Desayuno','60 g de avena con leche, una fruta y 2 huevos'],['Media mañana','Una fruta y un café con leche, o un yogur natural'],['Comida','90 g de arroz o pasta (en crudo), 170 g de pollo, pavo o pescado, ensalada con 1 cucharada de aceite'],['Merienda','Skyr o yogur griego con fruta y un puñado pequeño de frutos secos'],['Cena','200 g de patata o boniato, 150 g de pescado o carne magra y verduras']]],
 easy:['Ejemplo · día suave',[['Desayuno','2 tostadas integrales con tomate, aceite y jamón, café con leche'],['Media mañana','Una fruta o un puñado pequeño de frutos secos'],['Comida','Legumbres con verduras y 150 g de pollo o atún'],['Merienda','Skyr o queso fresco batido con frutos rojos'],['Cena','Tortilla de 2–3 huevos o pescado blanco, mucha verdura y un pan pequeño']]]};
const SIN_DEFICIT_NUT='Añade unos 60 g de arroz o pasta (en crudo) en la comida y una fruta (~300 kcal y ~75 g de carbohidratos más).';
const AVISO_COMIDA_NUT='Menú de ejemplo: las cantidades son orientativas y no están calculadas para cuadrar con las calorías del día. No es consejo médico ni de un dietista.';
let REGLAS_NUT=[['🏁 Carreras','Semana de carrera sin déficit, y 2 días antes de cada carrera, más carbohidratos'],['🛣️ Tiradas largas','Si pasan de 75 min, gel o bebida con carbohidratos durante la carrera. No cuenta para el déficit'],['🎄 Navidad','Del 24/12 al 1/01, mantener peso, no intentar bajar'],[`🎯 Al llegar a menos de ${LIMITE_NUT} kg`,'Sube a ~2400 kcal para mantener durante la preparación de la media'],['⚠️ Señales de alarma','Si duermes peor, notas las series pesadas o estás muy cansado varios días, sube ~200 kcal'],['⚖️ Pesarse','2–3 veces por semana, en ayunas. Fíjate en la media semanal. Regístralo en Garmin Connect y aparecerá aquí'],['🩺 Aviso','Orientación general, no consejo médico. Si tienes alguna condición de salud, consulta a un profesional']];
// Qué comer un día (specs 0053 y 0054): null si está fuera del plan. M: dayPlan().
// «Hoy sin déficit» solo si la fecha es la de hoy
function comidaDelDia(k,M,hoy){
 const nd=nutDay(k,M[k]);if(!nd)return null;
 const p=nd.personalizado;
 if(p)return {tipo:`Día ${nd.name.toLowerCase()} · menú personalizado`,col:nd.col,
  kp:[[`${nd.kcal} kcal`,'Calorías'],[nd.hc,'Carbohidratos'],[`~${p.proteina} g`,'Proteína'],[`~${p.grasa} g`,'Grasa']],
  menu:p.menu,sinDeficit:null,aviso:'Menú personalizado. Calorías y macronutrientes orientativos; no añadir automáticamente las 300 kcal del menú genérico.'};
 return {tipo:`Día ${nd.name.toLowerCase()}`,col:nd.col,
  kp:[[`${nd.kcal} kcal`,'Calorías'],[nd.hc,'Carbohidratos'],['~140 g','Proteína'],['~65 g','Grasa']],
  menu:MENUS_NUT[nd.type][1],
  sinDeficit:nd.why?`${k===hoy?'Hoy sin':'Sin'} déficit (${nd.why}). ${SIN_DEFICIT_NUT}`:null,
  aviso:AVISO_COMIDA_NUT}}
// La tarjeta de Hoy
const comidaDeHoy=(today,M)=>comidaDelDia(today,M,today);
// Calendario de comidas (spec 0054): meses del plan de lunes a domingo (null = hueco de otro mes), el detalle de cada
// día y el que sale elegido al abrir: hoy; si no está en el plan, el primero que venga o, si no queda, el último.
// hoy: null para que ningún detalle diga «hoy» (la app nativa guarda todos los días de una vez)
function calendarioNutricion(today,M,hoy){
 const claves=Object.keys(M).filter(k=>nutDay(k,M[k])).sort();
 if(!claves.length)return null;
 const mayus=s=>s[0].toUpperCase()+s.slice(1);
 const meses=[],dias={},fin=claves.at(-1).slice(0,7);
 // a mediodía, para que ningún cambio de hora mueva la fecha
 const d=new Date(claves[0].slice(0,7)+'-01T12:00');
 while(iso(d).slice(0,7)<=fin){
  const mes=iso(d).slice(0,7),celdas=Array((d.getDay()+6)%7).fill(null);
  const titulo=mayus(d.toLocaleDateString('es',{month:'long'}))+' '+d.getFullYear();
  while(iso(d).slice(0,7)===mes){
   const k=iso(d),nd=nutDay(k,M[k]),largo=d.toLocaleDateString('es',{weekday:'long',day:'numeric',month:'long'});
   celdas.push({fecha:k,dia:d.getDate(),col:nd?nd.col:null,tipo:nd?nd.name:null,etiqueta:`${largo}: ${nd?'día '+nd.name.toLowerCase():'fuera del plan'}`});
   if(nd)dias[k]={titulo:mayus(largo),sesion:M[k].label,comida:comidaDelDia(k,M,hoy)};
   d.setDate(d.getDate()+1)}
  while(celdas.length%7)celdas.push(null);
  meses.push({mes,titulo,semanas:Array.from({length:celdas.length/7},(_,i)=>celdas.slice(i*7,i*7+7))})}
 const inicial=dias[today]?today:claves.find(k=>k>today)||claves.at(-1);
 return {meses,dias,inicial,leyenda:['hard','mid','easy'].map(t=>[NUT[t][1],NUT[t][0]])}}
// Todo lo que enseña la sección, con los textos ya formateados como en el dashboard
function nutricionVista(today){
 const W=PL.weight,s=W.series,M=dayPlan(),meta=META_NUT;
 const cur=s.length?s.at(-1).kg:W.profile,src=s.length?'último pesaje · '+fD(s.at(-1).fecha+' 00:00'):'peso del perfil de Garmin';
 // gasto medio (Garmin) y proyección de pérdida de peso
 const SS=(PL.stats||[]).filter(r=>r.fecha<today&&r.kcal>0),av=a=>a.length?Math.round(a.reduce((x,r)=>x+r.kcal,0)/a.length):0;
 const gAll=av(SS),g30=av(SS.slice(-30));
 // La previsión va desde el primer día que puede tener déficit hasta la media del plan (spec 0063)
 const media=PL.races.find(x=>x.nombre.startsWith('Media'))||PL.races.at(-1),finPrevision=media.fecha;
 const inicioDeficit=Object.keys(M).sort().find(k=>!nutDay(k,M[k]).why)||PL.weeks[0].lunes;
 const proj=(gasto)=>{let kg=0,hit=null,eneKg=null,days=0,sumIn=0;const d=new Date(inicioDeficit+'T00:00'),end=new Date(finPrevision+'T00:00');
  while(d<=end){const k=iso(d),n=nutDay(k,M[k]);if(n){if(!n.why){sumIn+=n.kcalN;days++}
   if(cur&&!hit){kg+=(gasto-n.kcalN)/7700;if(cur-kg<=meta)hit=k}}
   if(k==='2027-01-31')eneKg=kg;d.setDate(d.getDate()+1)}
  return {hit,eneKg,inAvg:days?Math.round(sumIn/days):0}};
 const PG=proj(gAll),PP=proj(2400);
 const fx=v=>v.toLocaleString('es-ES',{minimumFractionDigits:1,maximumFractionDigits:1});
 const r=a=>a[0]===a[1]?'~'+a[0]:a.join('–');
 return {
  gasto:[[`${gAll.toLocaleString('es-ES')} kcal`,`Gasto medio diario según Garmin (${SS.length} días)`],[`${g30.toLocaleString('es-ES')} kcal`,'Gasto medio, últimos 30 días'],
   [`${PG.inAvg.toLocaleString('es-ES')} kcal`,'Lo que comerás de media en días con déficit'],[`${(gAll-PG.inAvg).toLocaleString('es-ES')} kcal`,'Déficit medio diario (gasto Garmin)'],
   [`${fx((gAll-PG.inAvg)*7/7700)} kg`,'Pérdida por semana (gasto Garmin)']],
  escenarios:[['Según Garmin',gAll,PG],['Prudente (Garmin suele sobrestimar)',2400,PP]].map(([n,g,P])=>[n,`${g.toLocaleString('es-ES')} kcal`,`${fx(Math.min(P.eneKg||0,(cur||0)-meta))} kg`,`${cur?fx(Math.max(meta,cur-(P.eneKg||0))):'–'} kg`,P.hit?fD(P.hit+' 00:00'):`después del ${fD(finPrevision+' 00:00')}`]),
  meta:META_TXT,
  notaGasto:NOTA_GASTO_NUT,
  // Lo que dice el plan y, al lado, lo que prevé esta misma pestaña con el gasto de Garmin (spec 0070)
  kpis:[[`${fR(cur)} kg`,'Peso actual',src],
   [`< ${LIMITE_NUT} kg`,'Objetivo',`Plan: ${PL.textos.objetivo.peso_plazo} · previsión: ${PG.hit?fD(PG.hit+' 00:00'):'después del '+fD(finPrevision+' 00:00')}`],
   [`${cur?fN(Math.max(0,cur-meta),1):'–'} kg`,`Faltan (hasta ${META_TXT})`,`Plan: ${PL.textos.objetivo.peso_ritmo} · previsto ~${fx(Math.max(0,(gAll-PG.inAvg)*7/7700))} kg por semana`],['~140 g','Proteína diaria','y ~65 g de grasa, todos los días']],
  tipos:CUANDO_NUT.map(([t,w])=>{const n=NUT[t];return {col:n[1],nombre:n[0],cuando:w,con:r(n[2]),sin:n[2][0]===n[2][1]?'~'+(n[2][0]+300):n[2].map(x=>x+300).join('–'),hc:r(n[3])+' g'}}),
  notaTipos:NOTA_TIPOS_NUT,
  peso:s.map(x=>({fecha:x.fecha,kg:x.kg})),sinPeso:SIN_PESO_NUT,
  menus:['hard','mid','easy'].map(t=>({titulo:MENUS_NUT[t][0],items:MENUS_NUT[t][1]})),
  reglas:REGLAS_NUT}}

function actualizarTextosNutricion(){
 META_NUT=PL.textos.objetivo.peso_kg;META_TXT=fR(META_NUT);LIMITE_NUT=Math.ceil(META_NUT);
 NOTA_GASTO_NUT=`Cálculo: (gasto − lo que comes) ÷ 7700 kcal por kg, desde el primer día con déficit. Sin déficit en semanas de carrera ni en los periodos marcados en el plan. Al llegar a ${META_TXT} kg pasas a comer para mantener. Es una estimación: el peso real dirá si hay que ajustar.`;
 NOTA_TIPOS_NUT=`Sin déficit: semanas de carrera y ${periodosNut()||'ningún otro periodo'}. Media semanal con déficit: ~2100 kcal frente a un gasto estimado de ~2400.`;
 REGLAS_NUT=[['🏁 Carreras','Semana de carrera sin déficit, y 2 días antes de cada carrera, más carbohidratos'],['🛣️ Tiradas largas','Si pasan de 75 min, gel o bebida con carbohidratos durante la carrera. No cuenta para el déficit'],['🎄 Navidad','Del 24/12 al 1/01, mantener peso, no intentar bajar'],[`🎯 Al llegar a menos de ${LIMITE_NUT} kg`,'Sube a ~2400 kcal para mantener durante la preparación de la media'],['⚠️ Señales de alarma','Si duermes peor, notas las series pesadas o estás muy cansado varios días, sube ~200 kcal'],['⚖️ Pesarse','2–3 veces por semana, en ayunas. Fíjate en la media semanal. Regístralo en Garmin Connect y aparecerá aquí'],['🩺 Aviso','Orientación general, no consejo médico. Si tienes alguna condición de salud, consulta a un profesional']];
}
