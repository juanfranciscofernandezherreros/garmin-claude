"""Textos fijos de la sección Nutrición (spec 0089, T015e). Traslado literal de ui/nutricion.js.

Generado una vez desde los valores de nutricion.js (sin cambios de texto). Solo datos: la lógica está en nutricion.py.
"""

CUANDO = [['hard', 'Series o umbral, tirada larga y carrera'],
 ['mid', 'Rodajes, activaciones, funcional, fuerza y cycling'],
 ['easy', 'Pilates, descanso, días libres y los jueves (salvo series, tirada larga o carrera)']]

MENUS = {'hard': ['Ejemplo · día duro',
          [['Desayuno', '80 g de avena con leche, un plátano y 2 huevos revueltos'],
           ['Media mañana', 'Una fruta y un yogur natural, o una tostada pequeña con pavo'],
           ['Comida',
            '120 g de arroz (en crudo), 180 g de pollo o pescado, ensalada con 1 cucharada de aceite'],
           ['Antes', '1–2 h antes de entrenar: una tostada con miel o una fruta'],
           ['Después', 'Yogur griego o skyr con fruta y un puñado de cereales'],
           ['Cena', '250 g de patata o boniato, 150 g de salmón o ternera magra, verduras']]],
 'mid': ['Ejemplo · día medio',
         [['Desayuno', '60 g de avena con leche, una fruta y 2 huevos'],
          ['Media mañana', 'Una fruta y un café con leche, o un yogur natural'],
          ['Comida',
           '90 g de arroz o pasta (en crudo), 170 g de pollo, pavo o pescado, ensalada con 1 cucharada de '
           'aceite'],
          ['Merienda', 'Skyr o yogur griego con fruta y un puñado pequeño de frutos secos'],
          ['Cena', '200 g de patata o boniato, 150 g de pescado o carne magra y verduras']]],
 'easy': ['Ejemplo · día suave',
          [['Desayuno', '2 tostadas integrales con tomate, aceite y jamón, café con leche'],
           ['Media mañana', 'Una fruta o un puñado pequeño de frutos secos'],
           ['Comida', 'Legumbres con verduras y 150 g de pollo o atún'],
           ['Merienda', 'Skyr o queso fresco batido con frutos rojos'],
           ['Cena', 'Tortilla de 2–3 huevos o pescado blanco, mucha verdura y un pan pequeño']]]}

SIN_PESO = 'Aún no hay pesajes en Garmin.<br>Regístralos en Garmin Connect (o con una báscula conectada) y la gráfica aparecerá tras la sincronización diaria.'

SIN_DEFICIT = 'Añade unos 60 g de arroz o pasta (en crudo) en la comida y una fruta (~300 kcal y ~75 g de carbohidratos más).'

AVISO_COMIDA = 'Menú de ejemplo: las cantidades son orientativas y no están calculadas para cuadrar con las calorías del día. No es consejo médico ni de un dietista.'

# {limite} se rellena con el límite de peso (ceil de la meta)
REGLAS = [['🏁 Carreras', 'Semana de carrera sin déficit, y 2 días antes de cada carrera, más carbohidratos'],
 ['🛣️ Tiradas largas',
  'Si pasan de 75 min, gel o bebida con carbohidratos durante la carrera. No cuenta para el déficit'],
 ['🎄 Navidad', 'Del 24/12 al 1/01, mantener peso, no intentar bajar'],
 ['🎯 Al llegar a menos de {limite} kg', 'Sube a ~2400 kcal para mantener durante la preparación de la media'],
 ['⚠️ Señales de alarma',
  'Si duermes peor, notas las series pesadas o estás muy cansado varios días, sube ~200 kcal'],
 ['⚖️ Pesarse',
  '2–3 veces por semana, en ayunas. Fíjate en la media semanal. Regístralo en Garmin Connect y aparecerá '
  'aquí'],
 ['🩺 Aviso',
  'Orientación general, no consejo médico. Si tienes alguna condición de salud, consulta a un profesional']]
