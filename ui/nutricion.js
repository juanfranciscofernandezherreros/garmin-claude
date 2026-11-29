/* Sección Nutrición (spec 0034) y comida del día en Hoy (spec 0053): cálculos y textos, ya formateados. Fuente única para el dashboard y la app nativa.
   build_dashboard.py lo incrusta antes de renderNu() y ui/exportar_app.js lo ejecuta con Node.
   Necesita PL, dayPlan(), nutDay(), NUT y ui/formato.js. Sin DOM. */
const META_NUT=69.5;
// Tabla «Calorías por tipo de día»: tipo y cuándo toca
const CUANDO_NUT=[['hard','Mié series · Sáb larga · carrera'],['mid','Lun funcional · Mar rodaje · Jue funcional fuerza · cycling'],['easy','Vie Pilates · Dom libre']];
const NOTA_GASTO_NUT='Cálculo: (gasto − lo que comes) ÷ 7700 kcal por kg, desde el 23/11. Sin déficit en semanas de carrera ni en Navidad. Al llegar a 69,5 kg pasas a comer para mantener. Es una estimación: el peso real dirá si hay que ajustar.';
const NOTA_TIPOS_NUT='Sin déficit: hasta el 22/11, semanas de carrera y Navidad (24/12–1/01). Media semanal con déficit: ~2100 kcal frente a un gasto estimado de ~2400.';
const SIN_PESO_NUT='Aún no hay pesajes en Garmin.<br>Regístralos en Garmin Connect (o con una báscula conectada) y la gráfica aparecerá tras la sincronización diaria.';
// Un menú de ejemplo por tipo de día (spec 0053). Las cantidades son orientativas: no están calculadas para cuadrar
const MENUS_NUT={hard:['Ejemplo · día duro',[['Desayuno','80 g de avena con leche, un plátano y 2 huevos revueltos'],['Comida','120 g de arroz (en crudo), 180 g de pollo o pescado, ensalada con 1 cucharada de aceite'],['Antes','1–2 h antes de entrenar: una tostada con miel o una fruta'],['Después','Yogur griego o skyr con fruta y un puñado de cereales'],['Cena','250 g de patata o boniato, 150 g de salmón o ternera magra, verduras']]],
 mid:['Ejemplo · día medio',[['Desayuno','60 g de avena con leche, una fruta y 2 huevos'],['Comida','90 g de arroz o pasta (en crudo), 170 g de pollo, pavo o pescado, ensalada con 1 cucharada de aceite'],['Merienda','Skyr o yogur griego con fruta y un puñado pequeño de frutos secos'],['Cena','200 g de patata o boniato, 150 g de pescado o carne magra y verduras']]],
 easy:['Ejemplo · día suave',[['Desayuno','2 tostadas integrales con tomate, aceite y jamón, café con leche'],['Comida','Legumbres con verduras y 150 g de pollo o atún'],['Merienda','Skyr o queso fresco batido con frutos rojos'],['Cena','Tortilla de 2–3 huevos o pescado blanco, mucha verdura y un pan pequeño']]]};
const SIN_DEFICIT_NUT='Añade unos 60 g de arroz o pasta (en crudo) en la comida y una fruta (~300 kcal y ~75 g de carbohidratos más).';
const AVISO_COMIDA_NUT='Menú de ejemplo: las cantidades son orientativas y no están calculadas para cuadrar con las calorías del día. No es consejo médico ni de un dietista.';
// Qué comer hoy (tarjeta de Hoy): null si el día está fuera del plan. M: dayPlan()
function comidaDeHoy(today,M){
 const nd=nutDay(today,M[today]);if(!nd)return null;
 return {tipo:`Día ${nd.name.toLowerCase()}`,col:nd.col,
  kp:[[`${nd.kcal} kcal`,'Calorías'],[nd.hc,'Carbohidratos'],['~140 g','Proteína'],['~65 g','Grasa']],
  menu:MENUS_NUT[nd.type][1],
  sinDeficit:nd.why?`Hoy sin déficit (${nd.why}). ${SIN_DEFICIT_NUT}`:null,
  aviso:AVISO_COMIDA_NUT}}
const REGLAS_NUT=[['🏁 Carreras','Semana de carrera sin déficit, y 2 días antes de cada carrera, más carbohidratos'],['🛣️ Tiradas largas','Si pasan de 75 min, gel o bebida con carbohidratos durante la carrera. No cuenta para el déficit'],['🎄 Navidad','Del 24/12 al 1/01, mantener peso, no intentar bajar'],['🎯 Al llegar a menos de 70 kg','Sube a ~2400 kcal para mantener durante la preparación de la media'],['⚠️ Señales de alarma','Si duermes peor, notas las series pesadas o estás muy cansado varios días, sube ~200 kcal'],['⚖️ Pesarse','2–3 veces por semana, en ayunas. Fíjate en la media semanal. Regístralo en Garmin Connect y aparecerá aquí'],['🩺 Aviso','Orientación general, no consejo médico. Si tienes alguna condición de salud, consulta a un profesional']];
// Todo lo que enseña la sección, con los textos ya formateados como en el dashboard
function nutricionVista(today){
 const W=PL.weight,s=W.series,M=dayPlan(),meta=META_NUT;
 const cur=s.length?s.at(-1).kg:W.profile,src=s.length?'último pesaje · '+fD(s.at(-1).fecha+' 00:00'):'peso del perfil de Garmin';
 const nd=nutDay(today,M[today]);
 // gasto medio (Garmin) y proyección de pérdida de peso
 const SS=(PL.stats||[]).filter(r=>r.fecha<today&&r.kcal>0),av=a=>a.length?Math.round(a.reduce((x,r)=>x+r.kcal,0)/a.length):0;
 const gAll=av(SS),g30=av(SS.slice(-30));
 const proj=(gasto)=>{let kg=0,hit=null,eneKg=null,days=0,sumIn=0;const d=new Date('2026-11-23T00:00'),end=new Date('2027-04-04T00:00');
  while(d<=end){const k=iso(d),n=nutDay(k,M[k]);if(n){if(!n.why){sumIn+=n.kcalN;days++}
   if(cur&&!hit){kg+=(gasto-n.kcalN)/7700;if(cur-kg<=meta)hit=k}}
   if(k==='2027-01-31')eneKg=kg;d.setDate(d.getDate()+1)}
  return {hit,eneKg,inAvg:days?Math.round(sumIn/days):0}};
 const PG=proj(gAll),PP=proj(2400);
 const fx=v=>v.toLocaleString('es-ES',{minimumFractionDigits:1,maximumFractionDigits:1});
 const d0=new Date(today+'T00:00');d0.setDate(d0.getDate()-((d0.getDay()+6)%7));
 const semana=[...Array(7)].map((_,i)=>{const x=new Date(d0);x.setDate(x.getDate()+i);const k=iso(x),n=nutDay(k,M[k]);
  return {d:['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][i]+' '+x.getDate(),hoy:k===today,col:n?n.col:null,nombre:n?n.name:null,kcal:n?n.kcal+' kcal':null,hc:n?'HC '+n.hc:null}});
 const r=a=>a[0]===a[1]?'~'+a[0]:a.join('–');
 return {
  gasto:[[`${gAll.toLocaleString('es-ES')} kcal`,`Gasto medio diario según Garmin (${SS.length} días)`],[`${g30.toLocaleString('es-ES')} kcal`,'Gasto medio, últimos 30 días'],
   [`${PG.inAvg.toLocaleString('es-ES')} kcal`,'Lo que comerás de media en días con déficit'],[`${(gAll-PG.inAvg).toLocaleString('es-ES')} kcal`,'Déficit medio diario (gasto Garmin)'],
   [`${fx((gAll-PG.inAvg)*7/7700)} kg`,'Pérdida por semana (gasto Garmin)']],
  escenarios:[['Según Garmin',gAll,PG],['Prudente (Garmin suele sobrestimar)',2400,PP]].map(([n,g,P])=>[n,`${g.toLocaleString('es-ES')} kcal`,`${fx(Math.min(P.eneKg||0,(cur||0)-meta))} kg`,`${cur?fx(Math.max(meta,cur-(P.eneKg||0))):'–'} kg`,P.hit?fD(P.hit+' 00:00'):'después del 4/04']),
  notaGasto:NOTA_GASTO_NUT,
  kpis:[[`${fR(cur)} kg`,'Peso actual',src],['< 70 kg','Objetivo','hacia finales de enero'],[`${cur?fN(Math.max(0,cur-69.5),1):'–'} kg`,'Faltan (hasta 69,5)','a ~0,3 kg por semana'],['~140 g','Proteína diaria','y ~65 g de grasa, todos los días']],
  hoy:nd?{titulo:`Hoy · ${fD(today+' 00:00')}`,col:nd.col,kp:[[nd.name,`Tipo de día (${M[today].label})`],[`${nd.kcal} kcal`,'Calorías'],[nd.hc,'Carbohidratos'],...(nd.why?[['Sin déficit',nd.why]]:[])]}:null,
  semana,
  tipos:CUANDO_NUT.map(([t,w])=>{const n=NUT[t];return {col:n[1],nombre:n[0],cuando:w,con:r(n[2]),sin:n[2][0]===n[2][1]?'~'+(n[2][0]+300):n[2].map(x=>x+300).join('–'),hc:r(n[3])+' g'}}),
  notaTipos:NOTA_TIPOS_NUT,
  peso:s.map(x=>({fecha:x.fecha,kg:x.kg})),sinPeso:SIN_PESO_NUT,
  menus:['hard','mid','easy'].map(t=>({titulo:MENUS_NUT[t][0],items:MENUS_NUT[t][1]})),
  reglas:REGLAS_NUT}}
