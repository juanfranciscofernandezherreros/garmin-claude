// Agenda de comidas (spec 0064). st.cm: apuntes ya leídos; st.cmDia: día a la vista; st.cmBorrador: lo escrito sin
// enviar, para no perderlo si la página se vuelve a pintar
let cmTurno=0;
async function cargarComidas(){
 const el=$('#cm'),turno=++cmTurno;if(!el)return;
 if(!st.cm)el.innerHTML='<div class="empty">Cargando tu agenda…</div>';
 try{const lista=await comidasApi('GET','');if(turno!==cmTurno)return;st.cm=lista;pintarComidas()}
 catch(e){if(turno!==cmTurno)return;
  el.innerHTML=`<p role="alert">${escN(e.message)}</p><button class="btn" type="button" id="cmreintentar">Reintentar</button>`;
  $('#cmreintentar').onclick=()=>cargarComidas()}}
function pintarComidas(){
 const el=$('#cm');if(!el||!st.cm)return;
 const hoy=iso(new Date());if(!st.cmDia||st.cmDia>hoy)st.cmDia=hoy;
 const dia=st.cmDia,lista=comidasDelDia(st.cm,dia),M=dayPlan(),nd=M[dia]&&nutDay(dia,M[dia]);
 const mover=n=>{const d=new Date(dia+'T12:00');d.setDate(d.getDate()+n);return iso(d)};
 const b=st.cmBorrador&&st.cmBorrador.dia===dia?st.cmBorrador:{dia,texto:'',momento:momentoPropuesto(new Date().getHours(),lista)};
 const opciones=sel=>MOMENTOS_COMIDA.map(([v,t])=>`<option value="${v}"${v===sel?' selected':''}>${t}</option>`).join('');
 el.innerHTML=`<div class="cmdia"><button type="button" class="back" data-dia="${mover(-1)}" aria-label="Día anterior">←</button>
  <input type="date" id="cmfecha" value="${dia}" max="${hoy}" aria-label="Día">
  <button type="button" class="back" data-dia="${mover(1)}" aria-label="Día siguiente"${dia>=hoy?' disabled':''}>→</button>${dia!==hoy?`<button type="button" class="back" data-dia="${hoy}">Hoy</button>`:''}</div>
  <div style="margin-top:10px"><b>${diaLargo(dia)}</b>${dia===hoy?' <span class="sm">· hoy</span>':''}${nd?` <span class="sm">· el plan recomienda un día <b style="color:${nd.col}">${nd.name.toLowerCase()}</b> (${nd.kcal} kcal)</span>`:''}</div>
  ${lista.length?lista.map(c=>`<div class="nota" data-id="${Number(c.id)}" data-momento="${Number(c.momento)}"><span class="cmm">${nombreMomento(c.momento)}</span><span class="nt">${escN(c.texto)}</span><span class="nbs"><button type="button" class="btn sec" data-ed>Editar</button><button type="button" class="btn sec" data-del>Borrar</button></span></div>`).join(''):'<div class="empty">Sin apuntes este día.</div>'}
  <form id="cmnueva" class="cmform"><select id="cmmomento" aria-label="Momento del día">${opciones(b.momento)}</select>
  <textarea id="cmtexto" maxlength="2000" rows="2" placeholder="Qué has comido" aria-label="Qué has comido" required>${escN(b.texto)}</textarea>
  <button class="btn" type="submit">Añadir</button></form><div id="cmerr" class="sm" role="alert" style="color:var(--warn)"></div>
  ${(()=>{const ds=diasConComidas(st.cm,14);return ds.length?`<div class="sm" style="margin-top:14px">Últimos días con apuntes</div><div class="cmhist">${ds.map(d=>`<button type="button" class="back${d.fecha===dia?' sel':''}" data-dia="${d.fecha}">${diaCorto(d.fecha)}/${d.fecha.slice(5,7)} · ${d.apuntes}</button>`).join('')}</div>`:''})()}`;
 const ver=k=>{if(k&&k<=hoy){st.cmDia=k;st.cmBorrador=null;pintarComidas()}};
 el.querySelectorAll('[data-dia]').forEach(x=>x.onclick=()=>ver(x.dataset.dia));
 $('#cmfecha').onchange=ev=>ver(ev.target.value);
 const guardarBorrador=()=>{st.cmBorrador={dia,texto:$('#cmtexto').value,momento:+$('#cmmomento').value}};
 $('#cmtexto').oninput=guardarBorrador;$('#cmmomento').onchange=guardarBorrador;
 const error=t=>{$('#cmerr').textContent=t};
 // Si falla, el formulario se queda como está para no perder lo escrito
 const enviar=async(boton,accion,despues)=>{boton.disabled=true;try{await accion();if(despues)despues();await cargarComidas()}catch(e){boton.disabled=false;error('No se ha guardado. '+e.message)}};
 $('#cmnueva').onsubmit=ev=>{ev.preventDefault();const texto=$('#cmtexto').value.trim(),momento=+$('#cmmomento').value;
  if(!texto){error('Escribe qué has comido.');return}
  enviar($('#cmnueva button'),()=>comidasApi('POST','',{fecha:dia,momento,texto}),()=>{st.cmBorrador=null})};
 el.querySelectorAll('.nota').forEach(fila=>{
  const id=Number(fila.dataset.id),borrar=fila.querySelector('[data-del]');
  borrar.onclick=()=>{if(confirm('¿Borrar este apunte?'))enviar(borrar,()=>comidasApi('DELETE','/'+id))};
  fila.querySelector('[data-ed]').onclick=()=>{
   const texto=fila.querySelector('.nt').textContent;
   fila.innerHTML=`<select aria-label="Momento del día">${opciones(+fila.dataset.momento)}</select><textarea rows="2" maxlength="2000" aria-label="Qué has comido">${escN(texto)}</textarea><span class="nbs"><button type="button" class="btn" data-ok>Guardar</button><button type="button" class="btn sec" data-cancel>Cancelar</button></span>`;
   fila.querySelector('[data-cancel]').onclick=()=>pintarComidas();
   const ok=fila.querySelector('[data-ok]');
   ok.onclick=()=>{const t=fila.querySelector('textarea').value.trim();
    if(!t){error('El texto no puede estar vacío.');return}
    enviar(ok,()=>comidasApi('PATCH','/'+id,{momento:+fila.querySelector('select').value,texto:t}))}}});
}
function renderNu(){
 // Cálculos y textos en ui/nutricion.js (spec 0034), los mismos que recibe la app nativa; aquí solo se pinta
 const today=iso(new Date()),V=nutricionVista(today),s=V.peso;
 const esc=t=>t.replace(/</g,'&lt;');
 let h=`<div class="grid">`+
  `<div class="card c12" style="border-left:4px solid var(--ac)"><h2>Mi agenda de comidas</h2><div id="cm"></div></div>`+
  `<div class="card c12" style="border-left:4px solid var(--ok)"><h2>Gasto y pérdida prevista</h2><div class="kp" style="margin-top:0">`+
   V.gasto.map(([b,t])=>`<div><b>${b}</b><span>${t}</span></div>`).join('')+`</div>`+
   `<div class="tw" style="max-height:none;margin-top:6px"><table><thead><tr><th>Escenario</th><th>Gasto diario</th><th>Perdido a 31/01</th><th>Peso a 31/01</th><th>Llegas a ${V.meta} kg</th></tr></thead><tbody>`+
   V.escenarios.map(e=>`<tr>${e.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')+
   `</tbody></table></div><div class="sm" style="margin-top:8px">${V.notaGasto}</div></div>`+
  V.kpis.map(([b,t,sm])=>`<div class="card kpi c3"><b>${esc(b)}</b><span>${t}</span><br><small>${sm}</small></div>`).join('');
 // calendario de comidas (spec 0054): lo pinta pintarCalNu() dentro de la tarjeta
 h+=`<div class="card c12"><h2>Calendario de comidas</h2><div id="ncal"></div></div>`;
 // tabla
 h+=`<div class="card c6"><h2>Calorías por tipo de día</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Tipo</th><th>Cuándo</th><th>Con déficit</th><th>Sin déficit</th><th>Carbohidratos</th></tr></thead><tbody>${V.tipos.map(t=>`<tr><td><span style="color:${t.col}">●</span> ${t.nombre}</td><td style="text-align:left;white-space:normal">${t.cuando}</td><td>${t.con}</td><td>${t.sin}</td><td>${t.hc}</td></tr>`).join('')}</tbody></table></div><div class="sm" style="margin-top:8px">${V.notaTipos}</div></div>`;
 h+=`<div class="card c6"><h2>Peso</h2><div id="wg"></div></div>`;
 // menús
 const menu=(t,items)=>`<div class="card c6"><h2>${t}</h2>${items.map((x,i)=>`<div style="display:flex;gap:12px;padding:7px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:110px">${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>`;
 V.menus.forEach(m=>{h+=menu(m.titulo,m.items)});
 h+=`<div class="card c12"><h2>Reglas</h2>${V.reglas.map((x,i)=>`<div style="display:flex;gap:12px;padding:7px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:190px">${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div></div>`;
 $('#nu').innerHTML=h;
 pintarCalNu();
 cargarComidas();
 if(s.length>=2)line($('#wg'),s.map(x=>+new Date(x.fecha+'T00:00')),[{y:s.map(x=>x.kg),color:'#0ea5e9',fmt:v=>fN(v,1)+' kg',label:'Peso'},{y:s.map(()=>70),color:'#22c55e',fmt:v=>fN(v,1)+' kg',label:'Objetivo'}],{xfmt:v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'})});
 else $('#wg').innerHTML=`<div class="empty">${V.sinPeso}</div>`}

