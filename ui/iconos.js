/* Iconos de la interfaz (spec 0087, FR-013): un único juego SVG monocromo que hereda el color del texto. Sin DOM.
   Los datos (ui/tipos.js, ui/plan.js, ui/nutricion.js, textos del plan y del entrenador) siguen usando emojis porque la
   app nativa los lee de datos.json; el dashboard los cambia por estos iconos al pintar (build_dashboard.py).
   Cada entrada: [trazos SVG en una rejilla de 24, nombre accesible o '' si es decorativo]. */
const ICONOS={
 correr:['<circle cx="14" cy="4" r="2"/><path d="M6 21l3.5-6 3.5 2.5V22M5 11.5l3.5-3.5 4.5.5 2.5 3.5 3.5 1M10 15l1.5-6"/>',''],
 caminar:['<circle cx="13" cy="4" r="2"/><path d="M9 22l2.5-7 2.5 3v4M8 12l2.5-4h3l2 4 2 1M11.5 15l1-7"/>',''],
 corazon:['<path d="M12 20s-7.5-4.6-9.2-9.4A4.8 4.8 0 0 1 12 6.6a4.8 4.8 0 0 1 9.2 4c-1.7 4.8-9.2 9.4-9.2 9.4z"/>',''],
 pesa:['<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9.5v5M20.5 9.5v5M6.5 12h11"/>',''],
 llama:['<path d="M12 3c.8 3.6 5 5.2 5 10a5 5 0 0 1-10 0c0-2.6 1.4-3.9 2-6 1.6 1 2.4 2.3 2.4 4 1.2-1.8 1.4-4.6.6-8z"/>',''],
 rayo:['<path d="M13 2 4.5 13.5h6.5L10 22l8.5-11.5H12z"/>',''],
 carretera:['<path d="M8 3 4 21M16 3l4 18M12 4v3M12 10.5v3M12 17v3"/>',''],
 meta:['<path d="M5 21V4h12l-2.5 4 2.5 4H5"/>',''],
 calma:['<circle cx="12" cy="5" r="2"/><path d="M12 8v6M6.5 11.5 12 13l5.5-1.5M4 18c3 0 5-2 8-2s5 2 8 2"/>',''],
 bici:['<circle cx="6" cy="17" r="3.5"/><circle cx="18" cy="17" r="3.5"/><path d="M6 17l3.5-7.5H15L18 17M9.5 9.5 12 17M13.5 6.5H16"/>',''],
 monte:['<path d="M3 20 9.5 9l3.5 6 2.5-3.5L21 20z"/>',''],
 descanso:['<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',''],
 aviso:['<path d="M12 3.5 2.5 20h19zM12 10v4.5M12 17.2v.1"/>','Aviso'],
 mas:['<path d="M12 5v14M5 12h14"/>',''],
 crono:['<circle cx="12" cy="13.5" r="7.5"/><path d="M12 10v3.5l2.5 2M9.5 2.5h5"/>',''],
 nadar:['<circle cx="16" cy="7" r="2"/><path d="M3 18c1.5 0 2.2-1.3 3.7-1.3S9 18 10.5 18s2.2-1.3 3.7-1.3S16.5 18 18 18s2.2-1.3 3-1.3M5 13.5l5-4 3 3 4-1"/>',''],
 remo:['<path d="M3 17c3 2 15 2 18 0M5 21 19 5M16 3.5l4.5 4.5"/>',''],
 raqueta:['<circle cx="10" cy="10" r="6"/><path d="M14.3 14.3 20.5 20.5M7 10h6M10 7v6"/>',''],
 arbol:['<path d="M12 2.5 6 11h3.5l-4 6.5h13l-4-6.5H18zM12 17.5V21"/>',''],
 diana:['<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>',''],
 balanza:['<path d="M12 3.5v17M7 20.5h10M4.5 7.5h15M4.5 7.5 2 13.5a2.5 2.5 0 0 0 5 0zM19.5 7.5 17 13.5a2.5 2.5 0 0 0 5 0z"/>',''],
 salud:['<path d="M6 3v5.5a4 4 0 0 0 8 0V3M10 12.5v2.5a4.5 4.5 0 0 0 9 0v-2"/><circle cx="19" cy="11" r="2"/>',''],
 sube:['<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',''],
 baja:['<path d="M3 7l6 6 4-4 8 8M15 17h6v-6"/>',''],
 calendario:['<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',''],
 reloj:['<rect x="6.5" y="6.5" width="11" height="11" rx="3"/><path d="M9 6.5 9.5 3h5l.5 3.5M9 17.5l.5 3.5h5l.5-3.5M12 9.5V12l1.5 1.5"/>',''],
 pulmones:['<path d="M12 4v7M12 11c-1.5 0-2.5 1-3 2.5M12 11c1.5 0 2.5 1 3 2.5M8.5 7C6 7 4 11 3.5 15.5c-.3 2.6 1.4 4 3.5 3.2 1.6-.6 2-2 2-3.7V8.5A1.5 1.5 0 0 0 8.5 7zM15.5 7c2.5 0 4.5 4 5 8.5.3 2.6-1.4 4-3.5 3.2-1.6-.6-2-2-2-3.7V8.5A1.5 1.5 0 0 1 15.5 7z"/>',''],
 enchufe:['<path d="M9 2v5M15 2v5M6 7h12v4a6 6 0 0 1-12 0zM12 17v5"/>',''],
 candado:['<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',''],
 oro:['<path d="M8 2.5l4 6 4-6"/><circle cx="12" cy="15" r="6.5"/><path d="M12 12.5v5"/>','1.º'],
 plata:['<path d="M8 2.5l4 6 4-6"/><circle cx="12" cy="15" r="6.5"/><path d="M10.2 13.3a2 2 0 0 1 3.6 1.2L10.2 18h3.6"/>','2.º'],
 bronce:['<path d="M8 2.5l4 6 4-6"/><circle cx="12" cy="15" r="6.5"/><path d="M10.3 12.5h3.2l-1.8 2.2a1.7 1.7 0 1 1-1.6 2.4"/>','3.º']};
// Emoji de los datos → icono. El selector de variación (FE0F) y las secuencias con ♂/♀ se aceptan.
const EMOJI_ICONO={'🏃':'correr','🚶':'caminar','🫀':'corazon','💪':'pesa','🏋':'pesa','🔥':'llama','⚡':'rayo','🛣':'carretera',
 '🏁':'meta','🧘':'calma','🚴':'bici','🥾':'monte','😴':'descanso','⚠':'aviso','➕':'mas','⏱':'crono','🏊':'nadar','🚣':'remo',
 '🎾':'raqueta','🎄':'arbol','🎯':'diana','⚖':'balanza','🩺':'salud','🔒':'candado','❤':'corazon','💓':'corazon','📈':'sube','📉':'baja','📅':'calendario','⌚':'reloj','🫁':'pulmones','⛰':'monte','🥇':'oro','🥈':'plata','🥉':'bronce'};
const EMOJI_RE=new RegExp('('+Object.keys(EMOJI_ICONO).join('|')+')(?:\\uFE0F)?(?:\\u200D[\\u2640\\u2642]\\uFE0F?)?','gu');
const EMOJI_HAY=new RegExp(EMOJI_RE.source,'u');  // sin g: test() no guarda la posición
// Un icono como texto SVG; con etiqueta, se anuncia (role="img"); sin ella, es decorativo
const icono=(clave,etiqueta)=>{const d=ICONOS[clave];if(!d)return '';const l=etiqueta??d[1];
 return `<svg class="i" viewBox="0 0 24 24" ${l?`role="img" aria-label="${l}"`:'aria-hidden="true"'}>${d[0]}</svg>`};
