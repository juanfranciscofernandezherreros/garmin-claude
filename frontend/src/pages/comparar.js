/* ---------- COMPARAR ENTRENAMIENTOS (spec 0081). Lógica en ui/comparar.js; aquí solo se pinta ---------- */
// Tocar una actividad de la lista: en modo de comparación la marca; si no, abre su detalle
function tocaAct(id){if(!st.cmp)return openAct(id);const r=D.find(x=>x.activityId==id);
 const m=marcarComparar(cmpSel(),r);st.cmp.sel=m.sel.map(x=>x.activityId);st.cmp.aviso=m.aviso;renderLs()}
function cmpSel(){return st.cmp.sel.map(id=>D.find(x=>x.activityId==id)).filter(Boolean)}
// Barra del modo de comparación: cuántas hay marcadas, avisos y botones
function cmpBarra(L){const b=$('#cmpbar');if(!st.cmp){b.innerHTML='';return}
 const sel=cmpSel(),av=st.cmp.aviso||avisoComparar(L,sel),n=sel.length;
 b.innerHTML=`<div class="cmpbar"><div><b>${n} de 2 marcadas</b>${n?` · ${ti(sel[0].type)[0]}`:''}<div class="sm">${n<2?'Toca dos actividades del mismo deporte. La más antigua será la referencia.':'Listas para comparar.'}</div>${av?`<div class="cmpav" role="status">${av}</div>`:''}</div>`+
  `<div class="cmpbtn"><button class="btn" id="cmpgo"${n<2?' disabled':''}>${n<2?`Comparar (falta${n?'':'n'} ${2-n})`:'Comparar'}</button><button class="btn sec" id="cmpno">Cancelar</button></div></div>`;
 $('#cmpgo').onclick=()=>openCmp();$('#cmpno').onclick=()=>{st.cmp=null;renderLs()}}
// Pantalla de la comparación, en el mismo panel que el detalle de una actividad
function openCmp(){const sel=cmpSel();if(sel.length<2)return;const c=compararActividades(sel[0],sel[1]);
 const cab=(r,et)=>{const t=ti(r.type);return `<div class="cmpact"><div class="ic" style="background:${t[2]}22">${t[1]}</div><div style="min-width:0"><div class="sm">${et}</div><b>${r.activityName||t[0]}</b><div class="sm">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)}</div></div></div>`};
 let h=`<button class="back" onclick="closeAct()">← Volver</button><h1 style="font-size:20px;margin:14px 0 4px">Comparar entrenamientos</h1>`;
 if(!c.comparable)h+=`<div class="cmpav" role="alert">${c.motivo}</div>`;
 else{
  h+=`<div class="sm">${c.deporte} · ${c.dias===1?'1 día':c.dias+' días'} entre las dos · los porcentajes son respecto a la más antigua</div><div class="cmpdos">${cab(c.ref,'Referencia (la más antigua)')}${cab(c.nueva,'Más reciente')}</div>`;
  h+=c.avisos.map(a=>`<div class="cmpav" role="note">⚠️ ${a}</div>`).join('');
  const lee=f=>f.sinDatos?'':f.color==='ok'?'mejora':f.color==='bad'?'empeora':f.sentido==='igual'?'igual':'';
  h+=`<div class="card" style="margin:12px 0"><h2>Diferencias</h2><div class="cmpfs">${c.filas.map(f=>`<div class="cmpf"><div><b>${f.etiqueta}</b><span>${fmtValorCmp(f.clave,f.ref)} → ${fmtValorCmp(f.clave,f.nueva)}</span></div>`+
   (f.sinDatos?`<div class="cmpd"><b>Sin datos</b></div>`:`<div class="cmpd"${f.color==='neutral'?'':` style="color:var(--${f.color})"`}><b>${fmtDifCmp(f.clave,f.dif)||'0'}</b><span>${fmtPctCmp(f.pct)}${lee(f)?' · '+lee(f):''}</span></div>`)+
   `<div class="cmpbr" aria-hidden="true">${f.sinDatos||!f.barra?'':`<i style="${f.barra<0?'right':'left'}:50%;width:${Math.abs(f.barra)/CMP_U.barra*50}%;background:var(--${f.color})"></i>`}</div></div>`).join('')}</div>`+
   `<div class="sm" style="margin-top:8px">Verde: mejora; rojo: empeora. En gris, lo que no es mejor ni peor por sí mismo o no se puede interpretar (por ejemplo, con distancias o desniveles muy distintos). Las barras llegan hasta ±${CMP_U.barra} %.</div></div>`;
  h+=`<div class="card"><h2>Resumen</h2><div id="cmpres" aria-live="polite"></div><div class="cmpbtn" style="margin-top:10px"><button class="btn sec" id="cmpcp">Copiar para Claude</button></div><div id="cmpcpm" class="sm" aria-live="polite"></div>`+
   `<div class="sm" style="margin-top:8px">El resumen se hace en este ordenador con las cifras de arriba; nada sale de él. «Copiar para Claude» copia esas cifras (sin nombre, fecha ni lugar) por si quieres pegarlas tú en Claude.</div></div>`}
 $('#drc').innerHTML=h;st.cmpAbierta=true;$('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden';
 if(c.comparable){cmpResumen(c);$('#cmpcp').onclick=()=>cmpCopiar(c)}}
// Resumen: se pinta después de las métricas; si falla, se explica y se puede reintentar
function cmpResumen(c){const el=$('#cmpres');el.innerHTML='<div class="sm">Preparando el resumen…</div>';
 setTimeout(()=>{try{el.innerHTML=resumenComparacion(c).map(f=>`<p style="margin:0 0 6px">${f}</p>`).join('')}
  catch(e){el.innerHTML='<div class="cmpav" role="alert">No se ha podido preparar el resumen. Las métricas de arriba son correctas.</div><button class="btn sec" id="cmpre">Reintentar</button>';$('#cmpre').onclick=()=>cmpResumen(c)}},60)}
// Copiar para Claude: al portapapeles o, si el navegador no deja, en un cuadro para copiarlo a mano
function cmpCopiar(c){const t=textoParaClaude(c),m=$('#cmpcpm'),aMano=()=>{m.innerHTML='<div style="margin:8px 0 4px">No se ha podido copiar solo. Selecciona el texto y cópialo:</div><textarea readonly rows="9" style="width:100%;font:inherit;font-size:12px;background:var(--bg);color:var(--tx);border:1px solid var(--bd);border-radius:8px;padding:8px"></textarea>';const ta=m.querySelector('textarea');ta.value=t;ta.focus();ta.select()};
 if(navigator.clipboard?.writeText)navigator.clipboard.writeText(t).then(()=>{m.textContent='Copiado. Pégalo en Claude si quieres que te lo explique.'},aMano);else aMano()}
$('#dr').onclick=e=>{if(e.target.id==='dr')closeAct()};addEventListener('keydown',e=>{if(e.key==='Escape')closeAct()});

