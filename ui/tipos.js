/* Tipos de actividad de Garmin (spec 0034): [nombre, icono, color]. Fuente única para el dashboard y la app nativa.
   build_dashboard.py lo incrusta donde estaba; ui/exportar_app.js lo exporta a datos.json. Sin DOM.
   Spec 0087: todos los nombres en español y con mayúscula inicial; un tipo que Garmin añada y no esté aquí sale como
   «Otra actividad», nunca con la clave en inglés. */
/* Paleta de categorías (spec 0087, FR-011 y FR-012): el único sitio con los colores de tipos de actividad, días del plan,
   fases, zonas y series. Va en hexadecimal porque ui/exportar_app.js la pasa a datos.json para la app nativa.
   Los colores de estado (bien, aviso, mal, neutro) y el acento son tokens CSS de build_dashboard.py, no de aquí. */
const PALETA={naranja:'#f97316',violeta:'#8b5cf6',purpura:'#a855f7',rosa:'#ec4899',carmin:'#f43f5e',rojo:'#ef4444',amarillo:'#eab308',verde:'#22c55e',turquesa:'#14b8a6',cian:'#06b6d4',azul:'#0ea5e9',indigo:'#6366f1',pizarra:'#64748b',gris:'#94a3b8',gris_claro:'#cbd5e1'};
const T={running:['Carrera','🏃',PALETA.naranja],treadmill_running:['Cinta','🏃',PALETA.naranja],trail_running:['Trail','🏃',PALETA.naranja],
 track_running:['Pista','🏃',PALETA.naranja],strength_training:['Fuerza','🏋️',PALETA.violeta],indoor_cardio:['Cardio en sala','⏱️',PALETA.pizarra],
 hiit:['HIIT','⏱️',PALETA.pizarra],pilates:['Pilates','🧘',PALETA.rosa],yoga:['Yoga','🧘‍♂️',PALETA.turquesa],cycling:['Ciclismo','🚴',PALETA.verde],
 indoor_cycling:['Spinning','🚴',PALETA.verde],paddelball:['Pádel','🎾',PALETA.amarillo],walking:['Caminata','🚶',PALETA.azul],
 hiking:['Senderismo','🥾',PALETA.azul],lap_swimming:['Natación','🏊',PALETA.cian],open_water_swimming:['Aguas abiertas','🏊',PALETA.cian],
 elliptical:['Elíptica','⏱️',PALETA.gris],stair_climbing:['Escaleras','⏱️',PALETA.gris],rowing:['Remo','🚣',PALETA.cian],
 indoor_rowing:['Remo en sala','🚣',PALETA.cian],breathwork:['Respiración','🧘',PALETA.rosa],other:['Otra actividad','⏱️',PALETA.pizarra]};
const ti=t=>T[t]||['Otra actividad','⏱️',PALETA.pizarra];
