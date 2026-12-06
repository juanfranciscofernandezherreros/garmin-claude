// Pruebas de ui/comparar.js (spec 0081). Lo lanza `comprobar.py comparar`: node ui/comparar_pruebas.js
// Carga formato.js, tipos.js y comparar.js como en el dashboard y comprueba los casos de la spec. Imprime JSON {errores, casos}.
const fs=require('fs'),path=require('path'),vm=require('vm');
for(const f of ['formato.js','tipos.js','comparar.js'])vm.runInThisContext(fs.readFileSync(path.join(__dirname,f),'utf8'),{filename:f});
const errores=[];let casos=0;
const igual=(nombre,v,esperado)=>{casos++;if(JSON.stringify(v)!==JSON.stringify(esperado))errores.push(`${nombre}: ${JSON.stringify(v)} en lugar de ${JSON.stringify(esperado)}`)};
const cierto=(nombre,v)=>{casos++;if(!v)errores.push(nombre)};
// Actividad de prueba: ritmo en s/km → velocidad en m/s
let id=0;const act=(o)=>({activityId:++id,type:'running',startTimeLocal:'2026-10-01 08:00:00',distance:5000,duration:1800,averageSpeed:1000/360,averageHR:150,maxHR:170,elevationGain:20,calories:400,...o});
const fila=(c,k)=>c.filas.find(f=>f.clave===k);

// SC-002: 5 km a 6:00 frente a 5 km a 5:30 → −30 s/km, −8,33 %, mejora en verde
{const a=act({}),b=act({startTimeLocal:'2026-11-01 08:00:00',duration:1650,averageSpeed:1000/330,averageHR:148});
 const c=compararActividades(b,a),r=fila(c,'ritmo');  // en orden inverso: la referencia sigue siendo la más antigua
 igual('referencia = la más antigua',c.ref.activityId,a.activityId);
 igual('ritmo: valores',[r.ref,r.nueva],[360,330]);
 igual('ritmo: diferencia',r.dif,-30);
 igual('ritmo: porcentaje',fmtPctCmp(r.pct),'−8,33 %');
 igual('ritmo: texto de la diferencia',fmtDifCmp('ritmo',r.dif),'−30 s/km');
 igual('ritmo: sentido y color',[r.sentido,r.color],['mejor','ok']);
 igual('FC media con mejor ritmo y condiciones parecidas',fila(c,'fc').color,'ok');
 igual('distancia, tiempo, FC máx, desnivel y kcal en neutro',['dist','tiempo','fcmax','desnivel','kcal'].map(k=>fila(c,k).color),['neutral','neutral','neutral','neutral','neutral']);
 igual('días entre las dos',c.dias,31);
 const R=resumenComparacion(c);
 cierto('resumen de 3 a 5 frases',R.length>=2&&R.length<=5);
 cierto('el resumen dice la mejora del ritmo',R.some(f=>f.includes('ha mejorado 30 s/km')&&f.includes('−8,33 %')));
 const T=textoParaClaude(c);
 cierto('texto para Claude sin nombre ni fecha',!T.includes('2026')&&!T.includes('Rodaje'));
 cierto('texto para Claude con el ritmo',T.includes('6:00 /km → 5:30 /km'))}

// SC-005: deportes distintos
{const c=compararActividades(act({}),act({type:'cycling'}));
 igual('ciclismo frente a carrera no comparables',c.comparable,false);
 cierto('motivo en español',/No son comparables: (Ciclismo y Carrera|Carrera y Ciclismo)/.test(c.motivo));
 const m=marcarComparar([act({})],act({type:'cycling'}));
 igual('no se marca otra de otro deporte',m.sel.length,1);
 cierto('aviso al marcar otro deporte',m.aviso&&m.aviso.startsWith('No son comparables'))}

// Datos incompletos y ceros (FR-009, FR-010)
{const c=compararActividades(act({averageHR:null,maxHR:undefined,elevationGain:0}),act({startTimeLocal:'2026-10-02 08:00:00',elevationGain:15,calories:0}));
 igual('sin FC → Sin datos',[fila(c,'fc').sinDatos,fmtValorCmp('fc',fila(c,'fc').ref)],[true,'Sin datos']);
 igual('Sin datos no tiene color ni diferencia',[fila(c,'fc').color,fila(c,'fc').dif,fila(c,'fc').pct],['neutral',null,null]);
 igual('referencia a cero: diferencia y porcentaje «—»',[fila(c,'desnivel').dif,fmtPctCmp(fila(c,'desnivel').pct)],[15,'—']);
 igual('nueva a cero: porcentaje −100 %',fmtPctCmp(fila(c,'kcal').pct),'−100,00 %');
 cierto('sin NaN ni Infinity',!JSON.stringify(c.filas).match(/NaN|Infinity/)&&!resumenComparacion(c).join(' ').match(/NaN|Infinity|undefined/));
 cierto('el resumen cuenta lo que falta',resumenComparacion(c).some(f=>f.startsWith('Sin datos de la FC media y la FC máxima')))}

// Condiciones distintas: aviso de cautela y neutro (FR-008, historia 2)
{const c=compararActividades(act({}),act({startTimeLocal:'2026-10-05 08:00:00',distance:10000,duration:3300,averageSpeed:1000/330,averageHR:140}));
 cierto('aviso por distancia',c.avisos.some(a=>a.startsWith('Las distancias son muy distintas')));
 igual('ritmo y FC en neutro con distancias distintas',[fila(c,'ritmo').color,fila(c,'fc').color],['neutral','neutral']);
 cierto('el resumen no dice «mejorado»',!resumenComparacion(c).join(' ').includes('mejorado'))
 const d=compararActividades(act({elevationGain:10}),act({startTimeLocal:'2026-10-05 08:00:00',elevationGain:200,averageSpeed:1000/330}));
 cierto('aviso por desnivel',d.avisos.some(a=>a.startsWith('El desnivel es muy distinto')));
 igual('ritmo neutro con desnivel distinto',fila(d,'ritmo').color,'neutral')}

// FC media más baja con peor ritmo: neutro; cambios de menos del 1 %: «igual»
{const c=compararActividades(act({}),act({startTimeLocal:'2026-10-05 08:00:00',averageSpeed:1000/380,averageHR:140}));
 igual('ritmo peor en rojo',fila(c,'ritmo').color,'bad');
 igual('FC más baja con peor ritmo en neutro',fila(c,'fc').color,'neutral');
 const d=compararActividades(act({}),act({startTimeLocal:'2026-10-05 08:00:00',averageSpeed:1000/358}));
 igual('menos del 1 % = igual y neutro',[fila(d,'ritmo').sentido,fila(d,'ritmo').color],['igual','neutral'])}

// Métricas por deporte
{const c=compararActividades(act({type:'cycling',averageSpeed:25/3.6,distance:30000}),act({type:'cycling',startTimeLocal:'2026-10-05 08:00:00',averageSpeed:27/3.6,distance:30000}));
 igual('ciclismo: velocidad en km/h',c.filas.map(f=>f.clave),['dist','tiempo','velocidad','fc','fcmax','desnivel','kcal']);
 igual('ciclismo: más velocidad en verde',[fila(c,'velocidad').ref,fila(c,'velocidad').nueva,fila(c,'velocidad').color],[25,27,'ok']);
 const f=compararActividades(act({type:'strength_training',distance:0}),act({type:'strength_training',startTimeLocal:'2026-10-05 08:00:00',distance:0}));
 igual('fuerza: sin distancia ni ritmo',f.filas.map(x=>x.clave),['tiempo','fc','fcmax','kcal']);
 igual('fuerza: todo neutro',f.filas.every(x=>x.color==='neutral'),true)}

// Avisos de la lista (casos límite)
igual('sin actividades',avisoComparar([],[]),'No hay actividades para comparar con estos filtros.');
cierto('una sola del deporte',(avisoComparar([act({}),act({type:'cycling'})],[])||'').includes('al menos dos'));
igual('dos del mismo deporte: sin aviso',avisoComparar([act({}),act({})],[]),null);
{const a=act({});cierto('una marcada y es la única de su deporte',(avisoComparar([a,act({type:'yoga'}),act({type:'yoga'})],[a])||'').startsWith('Solo hay una actividad de carrera'))}
// Marcar y desmarcar
{const a=act({}),b=act({}),c=act({});let s=marcarComparar([],a).sel;s=marcarComparar(s,b).sel;
 igual('dos marcadas',s.length,2);igual('una tercera no entra',marcarComparar(s,c).sel.length,2);igual('desmarcar',marcarComparar(s,a).sel.length,1)}

console.log(JSON.stringify({errores,casos}));
