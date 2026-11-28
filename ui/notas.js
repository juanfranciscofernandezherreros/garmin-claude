/* Notas tipo agenda (spec 0042). Regla de agrupación que la app nativa repite igual (NotasPantalla.kt → agruparNotas):
   los días de hoy en adelante van primero (el más próximo arriba) y después los pasados (el más reciente arriba).
   Dentro de un día, las notas van en orden de creación (id). Sin DOM. */
function agruparNotas(notas, hoy){
 const porDia={};
 (notas||[]).forEach(n=>{(porDia[n.fecha]=porDia[n.fecha]||[]).push(n)});
 Object.keys(porDia).forEach(k=>porDia[k].sort((a,b)=>a.id-b.id));
 const claves=Object.keys(porDia);
 const proximos=claves.filter(k=>k>=hoy).sort();
 const pasados=claves.filter(k=>k<hoy).sort().reverse();
 return [...proximos,...pasados].map(k=>({fecha:k,hoy:k===hoy,futuro:k>hoy,notas:porDia[k]}));
}
