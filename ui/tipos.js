/* Tipos de actividad de Garmin (spec 0034): [nombre, icono, color]. Fuente única para el dashboard y la app nativa.
   build_dashboard.py lo incrusta donde estaba; ui/exportar_app.js lo exporta a datos.json. Sin DOM.
   Spec 0087: todos los nombres en español y con mayúscula inicial; un tipo que Garmin añada y no esté aquí sale como
   «Otra actividad», nunca con la clave en inglés. */
const T={running:['Carrera','🏃','#f97316'],treadmill_running:['Cinta','🏃','#fb923c'],trail_running:['Trail','🏃','#c2410c'],
 track_running:['Pista','🏃','#ea580c'],strength_training:['Fuerza','🏋️','#8b5cf6'],indoor_cardio:['Cardio en sala','⏱️','#64748b'],
 hiit:['HIIT','⏱️','#475569'],pilates:['Pilates','🧘','#ec4899'],yoga:['Yoga','🧘‍♂️','#14b8a6'],cycling:['Ciclismo','🚴','#22c55e'],
 indoor_cycling:['Spinning','🚴','#16a34a'],paddelball:['Pádel','🎾','#eab308'],walking:['Caminata','🚶','#0ea5e9'],
 hiking:['Senderismo','🥾','#0284c7'],lap_swimming:['Natación','🏊','#06b6d4'],open_water_swimming:['Aguas abiertas','🏊','#0891b2'],
 elliptical:['Elíptica','⏱️','#94a3b8'],stair_climbing:['Escaleras','⏱️','#94a3b8'],rowing:['Remo','🚣','#0d9488'],
 indoor_rowing:['Remo en sala','🚣','#0f766e'],breathwork:['Respiración','🧘','#a78bfa'],other:['Otra actividad','⏱️','#64748b']};
const ti=t=>T[t]||['Otra actividad','⏱️','#64748b'];
