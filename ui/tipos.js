/* Tipos de actividad de Garmin (spec 0034): [nombre, icono, color]. Fuente única para el dashboard y la app nativa.
   generar_dashboard.py lo incrusta donde estaba; ui/exportar_app.js lo exporta a datos.json. Sin DOM. */
const T={running:['Carrera','🏃','#f97316'],treadmill_running:['Cinta','🏃','#fb923c'],strength_training:['Fuerza','🏋️','#8b5cf6'],pilates:['Pilates','🧘','#ec4899'],yoga:['Yoga','🧘‍♂️','#14b8a6'],cycling:['Ciclismo','🚴','#22c55e'],indoor_cycling:['Spinning','🚴','#16a34a'],paddelball:['Pádel','🎾','#eab308'],walking:['Caminata','🚶','#0ea5e9']};
const ti=t=>T[t]||[t.replace(/_/g,' '),'⏱️','#64748b'];
