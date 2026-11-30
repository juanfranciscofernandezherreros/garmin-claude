/* Agenda de comidas (spec 0064): orden, días y llamadas a api/comidas. Sin DOM. */
// El número es lo que se guarda: también da el orden dentro del día
const MOMENTOS_COMIDA=[[1,'Desayuno'],[2,'Media mañana'],[3,'Comida'],[4,'Merienda'],[5,'Cena'],[6,'Otro']];
const nombreMomento=m=>(MOMENTOS_COMIDA.find(x=>x[0]===m)||[0,'Otro'])[1];
const comidasDelDia=(lista,fecha)=>(lista||[]).filter(c=>c.fecha===fecha).sort((a,b)=>a.momento-b.momento||a.id-b.id);
// Los últimos días con apuntes, del más reciente al más antiguo
function diasConComidas(lista,cuantos){
 const n={};(lista||[]).forEach(c=>{n[c.fecha]=(n[c.fecha]||0)+1});
 return Object.keys(n).sort().reverse().slice(0,cuantos).map(fecha=>({fecha,apuntes:n[fecha]}))}
// El momento que se propone al apuntar: el primero que todavía no tiene nada, según la hora
function momentoPropuesto(hora,delDia){
 const porHora=hora<11?1:hora<13?2:hora<16?3:hora<20?4:5;
 return delDia.some(c=>c.momento===porHora)?6:porHora}
const COMIDAS_AVISO='La agenda de comidas se escribe y se lee en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, no puede guardar.';
async function comidasApi(metodo,ruta,cuerpo){
 if(!location.protocol.startsWith('http'))throw new Error(COMIDAS_AVISO);
 let r,d;
 try{r=await fetch('api/comidas'+ruta,{method:metodo,headers:{'X-Notas':'1','Content-Type':'application/json'},body:cuerpo?JSON.stringify(cuerpo):undefined})}
 catch(e){throw new Error('No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat».')}
 // Sin el programa (otro servidor o la app del móvil) no llega JSON
 if(!(r.headers.get('content-type')||'').includes('application/json'))throw new Error(COMIDAS_AVISO);
 try{d=await r.json()}catch(e){throw new Error('Respuesta no válida.')}
 if(!r.ok)throw new Error(d.error||'No se ha podido completar.');
 return d;
}
