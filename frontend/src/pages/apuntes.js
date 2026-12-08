/* ---------- NOTAS (spec 0042): agenda de notas guardada en Supabase ---------- */
/*__NOTAS_JS__*/
/*__COMIDAS_JS__*/
/*__ARTICULOS_JS__*/
const escN=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// Las guarda notas_local.py, el programa que sirve el dashboard en el ordenador («Abrir dashboard.bat»)
let notasTurno=0;
const NOTAS_AVISO='Las notas se escriben y se leen en el ordenador: abre el dashboard con «Abrir dashboard.bat». Si abres el fichero suelto o usas el móvil, esta pestaña no puede guardarlas.';
class NotasError extends Error{constructor(texto,sinPrograma){super(texto);this.sinPrograma=!!sinPrograma}}
async function notasApi(metodo,ruta,cuerpo){
 if(!location.protocol.startsWith('http'))throw new NotasError(NOTAS_AVISO,true);
 let r,d;
 try{r=await fetch('api/notas'+ruta,{method:metodo,headers:{'X-Notas':'1','Content-Type':'application/json'},body:cuerpo?JSON.stringify(cuerpo):undefined})}
 catch(e){throw new NotasError('No responde el programa del dashboard. Vuelve a abrirlo con «Abrir dashboard.bat».',true)}
 // Sin el programa (otro servidor o la app del móvil) no llega JSON
 if(!(r.headers.get('content-type')||'').includes('application/json'))throw new NotasError(NOTAS_AVISO,true);
 try{d=await r.json()}catch(e){throw new NotasError('Respuesta no válida.')}
 if(!r.ok)throw new NotasError(d.error||'No se ha podido completar.');
 return d;
}
function notasDia(d){
 return `<div class="card c12" style="border-left:4px solid ${d.hoy?'var(--ac)':d.futuro?'var(--neutral)':'var(--bd)'}"><b>${diaLargo(d.fecha)}</b>${d.hoy?' <span class="sm">· hoy</span>':''}`+
  d.notas.map(n=>`<div class="nota" data-id="${Number(n.id)}"><span class="nt">${escN(n.texto)}</span><span class="nbs"><button class="btn sec" data-ed="${Number(n.id)}">Editar</button><button class="btn sec" data-del="${Number(n.id)}">Borrar</button></span></div>`).join('')+`</div>`;
}
async function renderNo(){
 const el=$('#no'),turno=++notasTurno;
 el.innerHTML='<div class="empty">Cargando notas…</div>';
 let notas;
 try{notas=await notasApi('GET','')}
 catch(e){if(turno!==notasTurno)return;
  el.innerHTML=`<div class="card c12"><h2>Tus notas</h2><p>Una agenda de notas por fecha.</p><p role="alert">${escN(e.message)}</p><button class="btn" id="nreintentar">Reintentar</button></div>`;
  el.querySelector('#nreintentar').onclick=()=>renderNo();return}
 if(turno!==notasTurno)return;
 const dias=agruparNotas(notas,iso(new Date()));
 el.innerHTML=`<div class="grid"><div class="card c12 nform"><h2>Nueva nota</h2><form id="nnueva"><input type="date" id="nfecha" value="${iso(new Date())}" aria-label="Fecha" required>
  <textarea id="ntexto" maxlength="2000" rows="3" placeholder="Qué quieres apuntar" aria-label="Texto de la nota" required></textarea>
  <button class="btn" type="submit">Añadir nota</button></form><div id="nerr" class="sm" role="alert" style="color:var(--warn)"></div></div>`+
  (dias.length?dias.map(notasDia).join(''):'<div class="card c12"><div class="empty">Todavía no hay notas.</div></div>')+`</div>`;
 notasEnlazar(el);
}
function notasEnlazar(el){
 const fallo=e=>{el.querySelector('#nerr').textContent='No se ha guardado. '+e.message;el.querySelector('#nerr').scrollIntoView({block:'nearest'})};
 // Si falla, el formulario se queda como está para no perder lo escrito
 const enviar=async(boton,accion)=>{boton.disabled=true;try{await accion();renderNo()}catch(e){boton.disabled=false;fallo(e)}};
 el.querySelector('#nnueva').onsubmit=ev=>{ev.preventDefault();
  const f=el.querySelector('#nfecha').value,t=el.querySelector('#ntexto').value.trim();
  if(!f||!t){el.querySelector('#nerr').textContent='Falta la fecha o el texto.';return}
  enviar(el.querySelector('#nnueva button'),()=>notasApi('POST','',{fecha:f,texto:t}))};
 el.querySelectorAll('[data-del]').forEach(b=>b.onclick=()=>{if(confirm('¿Borrar esta nota?'))enviar(b,()=>notasApi('DELETE','/'+b.dataset.del))});
 el.querySelectorAll('[data-ed]').forEach(b=>b.onclick=()=>{
  const fila=b.closest('.nota'),texto=fila.querySelector('.nt').textContent;
  fila.innerHTML=`<textarea rows="3" maxlength="2000" aria-label="Texto de la nota">${escN(texto)}</textarea><span class="nbs"><button class="btn" data-ok>Guardar</button><button class="btn sec" data-cancel>Cancelar</button></span>`;
  fila.querySelector('[data-cancel]').onclick=()=>renderNo();
  fila.querySelector('[data-ok]').onclick=ev=>{const t=fila.querySelector('textarea').value.trim();
   if(!t){el.querySelector('#nerr').textContent='El texto no puede estar vacío.';return}
   enviar(ev.target,()=>notasApi('PATCH','/'+Number(fila.dataset.id),{texto:t}))};
 });
}

