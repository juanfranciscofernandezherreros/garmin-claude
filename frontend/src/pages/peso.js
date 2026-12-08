/* ---------- PESO (spec 0060): mediciones de la báscula. Cálculos en ui/peso.js; aquí solo se pinta ---------- */
/*__PESO_JS__*/
function renderPs(){
 const B=basculaDatos(iso(new Date()));
 const fl=d=>new Date(d+'T00:00').toLocaleDateString('es',{weekday:'long',day:'numeric',month:'long'});
 const fc=d=>new Date(d+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short'});
 const val=(v,dec)=>v==null?'–':fN(v,dec);
 const rev=`<div class="sm">Revisión de los lunes · próxima: ${fl(B.proxima)}</div>`;
 if(B.vacio){$('#ps').innerHTML=`<div class="grid"><div class="card c12"><h2>Última medición</h2>${rev}<div class="empty">${B.aviso}</div></div></div>`;return}
 const col=e=>e==='ok'?'var(--ok)':e==='bad'?'var(--bad)':'var(--mut)';
 const dif=c=>c.desde==null?'<span class="sm">primera medición</span>':!c.dif?`<span class="sm">= desde el ${fc(c.desde)}</span>`:
  `<span style="color:${col(c.estado)};font-weight:600">${c.dif>0?'▲ +':'▼ −'}${fN(Math.abs(c.dif),c.dec)}${c.unidad?' '+c.unidad:''}</span> <span class="sm">desde el ${fc(c.desde)}</span>`;
 let h=`<div class="grid"><div class="card c12" style="border-left:4px solid var(--ac)"><h2>Última medición</h2>`+
  `<div><b>${fl(B.fecha)}</b> · báscula · ${B.mediciones} ${B.mediciones===1?'medición':'mediciones'}</div>${rev}</div>`+
  B.campos.map(c=>`<div class="card kpi c3"><b>${val(c.valor,c.dec)}${c.unidad?` <small>${c.unidad}</small>`:''}</b><span>${c.nombre}</span><br><small>${dif(c)}</small></div>`).join('');
 h+=`<div class="card c6"><h2>Evolución del peso</h2><div id="psg1"></div></div><div class="card c6"><h2>Grasa y agua</h2><div id="psg2"></div></div>`;
 h+=`<div class="card c12"><h2>Historial de la báscula</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Fecha</th>${B.columnas.map(c=>`<th>${c.nombre}${c.unidad?` (${c.unidad})`:''}</th>`).join('')}</tr></thead><tbody>`+
  B.historial.map(m=>`<tr><td>${fD(m.fecha+' 00:00')}</td>${B.columnas.map(c=>`<td>${val(m[c.clave],c.dec)}</td>`).join('')}</tr>`).join('')+`</tbody></table></div></div></div>`;
 $('#ps').innerHTML=h;
 const xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'}),t=x=>+new Date(x.fecha+'T00:00');
 const graf=(el,A,Bs,ua,ub,na,nb,ca,cb)=>{if(A.length<2){el.innerHTML=`<div class="empty">Con dos mediciones aparece la gráfica.</div>`;return}
  const mapa=Object.fromEntries(Bs.map(x=>[x.fecha,x.y]));
  line(el,A.map(t),[{y:A.map(x=>x.y),color:ca,fmt:v=>fN(v,1)+' '+ua,label:na},{y:A.map(x=>mapa[x.fecha]??null),color:cb,fmt:v=>fN(v,1)+' '+ub,label:nb}],{xfmt:xf,dots:true});
  el.insertAdjacentHTML('beforeend',`<div class="sm" style="margin-top:4px"><span style="color:${ca}">●</span> ${na} · <span style="color:${cb}">●</span> ${nb} · cada línea con su escala</div>`)};
 graf($('#psg1'),B.series.peso,B.series.musculo,'kg','kg','Peso','Músculo','#0ea5e9','#8b5cf6');
 graf($('#psg2'),B.series.grasa,B.series.agua,'%','%','Grasa','Agua','#f97316','#14b8a6')}

