/* Formato y fechas (spec 0034): números, tiempos, ritmos y fechas en español, como se ven en el dashboard.
   Fuente única para el dashboard y la app nativa: build_dashboard.py lo incrusta al principio del script y
   ui/exportar_app.js lo carga antes que el resto, así los textos exportados salen con el mismo formato. Sin DOM. */
const RUN=t=>t==='running'||t==='treadmill_running';
const pad=n=>String(n).padStart(2,'0');
const fT=s=>{s=Math.round(s);const h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h?`${h}h ${pad(m)}m`:`${m}:${pad(s%60)}`};
const fP=v=>{if(!(v>0.3))return'–';const m=1000/v/60;return Math.floor(m)+':'+pad(Math.round(m%1*60)%60)};
// Decimales con coma para mostrar (spec 0009). Las coordenadas SVG siguen con toFixed.
const fR=v=>v==null?'–':String(v).replace('.',',');  // valor ya redondeado: solo cambia el separador
const fN=(v,d=1)=>v==null||isNaN(v)?'–':(+v).toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:false});
const fD=s=>new Date(s.replace(' ','T')).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
const dayKey=s=>s.slice(0,10);
const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const wkOf=s=>{const x=new Date(s.slice(0,10)+'T00:00');x.setDate(x.getDate()-((x.getDay()+6)%7));return iso(x)};
const fH=h=>h==null?'–':Math.floor(h)+' h '+pad(Math.round(h%1*60)%60);
const fdS=d=>new Date(d+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric',month:'short'});
const lc=s=>/^[A-ZÁÉÍÓÚ][a-záéíóúñ]/.test(s)?s[0].toLowerCase()+s.slice(1):s;
const roto = ;  // error de sintaxis a propósito (prueba de CI, spec 0085)
