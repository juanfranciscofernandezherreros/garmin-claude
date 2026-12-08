let D=JSON.parse(dj.textContent),X=JSON.parse(xj.textContent);
/*__TIPOS_JS__*/
/*__FORMATO_JS__*/
const $=s=>document.querySelector(s);
const tip=$('#tip');
function tipOn(e,h){tip.innerHTML=h;tip.style.display='block';tip.style.left=Math.min(e.clientX+12,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=(e.clientY+14)+'px'}
const tipOff=()=>tip.style.display='none';
let st={range:0,type:'all',tab:'hoy',q:'',sort:'date',met:'km',pm:'',pd:'',nm:'',nd:''};
const cutoff=()=>st.range?iso(new Date(Date.now()-st.range*864e5)):'';
const filt=()=>filtrarActividades(st.range,st.type);  // ui/actividad.js (spec 0034)

