/* ---------- gráficos ---------- */
// paso: lista de pasos posibles para el eje (p. ej. [1,2,3] horas); el eje sube al múltiplo siguiente con ≤ 4 intervalos (spec 0017)
function bars(el,data,{fmt=v=>v,color='var(--ac)',h=190,colors,paso,tfmt}={}){
 const W=640,p=30,n=data.length;if(!n){el.innerHTML='<div class="empty">Sin datos</div>';return}
 let mx=Math.max(1e-9,...data.map(d=>d[1])),nt=3;
 if(paso){const s=paso.find(s=>Math.ceil(mx/s)<=4)||paso.at(-1);nt=Math.max(1,Math.ceil(mx/s));mx=nt*s}
 const bw=(W-p)/n,ch=h-p-8,tf=tfmt||fmt;
 let s=`<svg viewBox="0 0 ${W} ${h}">`;
 for(let i=0;i<=nt;i++){const y=8+ch*(1-i/nt);s+=`<line x1="${p}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--bd)"/><text x="${p-4}" y="${y+3}" text-anchor="end">${tf(mx*i/nt)}</text>`}
 data.forEach((d,i)=>{const bh=ch*d[1]/mx,x=p+i*bw;
  s+=`<rect data-i="${i}" x="${x+bw*.12}" y="${8+ch-bh}" width="${bw*.76}" height="${Math.max(bh,0)}" rx="${Math.min(3,bw/4)}" fill="${colors?colors[i]:color}"/>`;
  if(n<=14||i%Math.ceil(n/10)==0)s+=`<text x="${x+bw/2}" y="${h-10}" text-anchor="middle">${d[2]||d[0]}</text>`});
 el.innerHTML=s+'</svg>';
 el.querySelectorAll('rect').forEach(r=>{const d=data[+r.dataset.i];r.onmousemove=e=>tipOn(e,`<b>${d[3]||d[0]}</b><br>${fmt(d[1])}`);r.onmouseleave=tipOff;r.style.opacity=.9;})}
function line(el,xs,sers,{h=150,xfmt=v=>v,invert=false,W=640,dots=false}={}){
 // sers:[{y:[],color,fmt,label}]
 const p=38,H=h,x0=xs[0],x1=xs.at(-1)||1;
 const S=sers.map(q=>{const v=q.y.filter(a=>a!=null);let lo=Math.min(...v),hi=Math.max(...v);if(!v.length){return null}if(hi==lo){hi+=1;lo-=1}const pd=(hi-lo)*.08;return{...q,lo:lo-pd,hi:hi+pd}}).filter(Boolean);
 if(!S.length||xs.length<2){el.innerHTML='<div class="empty">Sin datos</div>';return}
 const X_=v=>p+(W-p-6)*(v-x0)/(x1-x0||1);
 const Y=(q,v)=>{const f=(v-q.lo)/(q.hi-q.lo);return 8+(H-26)*(invert?f:1-f)};
 let s=`<svg viewBox="0 0 ${W} ${H}">`;
 const q0=S[0];for(let i=0;i<=2;i++){const v=q0.lo+(q0.hi-q0.lo)*i/2,y=Y(q0,v);s+=`<line x1="${p}" x2="${W-6}" y1="${y}" y2="${y}" stroke="var(--bd)"/><text x="${p-4}" y="${y+3}" text-anchor="end">${q0.fmt(v)}</text>`}
 S.forEach(q=>{let d='';q.y.forEach((v,i)=>{if(v!=null)d+=(d&&q.y[i-1]!=null?'L':'M')+X_(xs[i]).toFixed(1)+' '+Y(q,v).toFixed(1)});
  s+=`<path d="${d}" fill="none" stroke="${q.color}" stroke-width="1.8" stroke-linejoin="round"/>`;
  if(dots)q.y.forEach((v,i)=>{if(v!=null)s+=`<circle cx="${X_(xs[i]).toFixed(1)}" cy="${Y(q,v).toFixed(1)}" r="${i===q.y.length-1?3.5:2}" fill="${q.color}"/>`})});
 s+=`<text x="${p}" y="${H-4}">${xfmt(x0)}</text><text x="${W-6}" y="${H-4}" text-anchor="end">${xfmt(x1)}</text>`;
 s+=`<line id="cx" y1="8" y2="${H-18}" stroke="var(--mut)" opacity="0" /><rect class="hov" x="${p}" y="0" width="${W-p}" height="${H-14}" fill="transparent"/></svg>`;
 el.innerHTML=s;const svg=el.firstChild,ov=svg.querySelector('.hov'),cx=svg.querySelector('#cx');
 ov.onmousemove=e=>{const r=svg.getBoundingClientRect(),fx=(e.clientX-r.left)/r.width*W,t=x0+(fx-p)/(W-p-6)*(x1-x0);
  let b=0,bd=1e18;xs.forEach((v,i)=>{const dd=Math.abs(v-t);if(dd<bd){bd=dd;b=i}});
  cx.setAttribute('x1',X_(xs[b]));cx.setAttribute('x2',X_(xs[b]));cx.setAttribute('opacity',.6);
  tipOn(e,`<b>${xfmt(xs[b])}</b>`+S.map(q=>`<br><span style="color:${q.color}">●</span> ${q.label}: ${q.y[b]==null?'–':q.fmt(q.y[b])}`).join(''))};
 ov.onmouseleave=()=>{tipOff();cx.setAttribute('opacity',0)}}

