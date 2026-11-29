# 0053 — Hoy enseña qué comer (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** funcionalidad
- **Afecta a:** pestañas Hoy y Nutrición: `ui/nutricion.js`, `build_dashboard.py`, `ui/exportar_app.js`, `android/` (`HoyPantalla.kt`, `App.kt`, `Datos.kt`, `paridad.json`) y documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Hoy solo enseña las calorías del día. Para saber qué comer hay que ir a Nutrición, donde hay menús de ejemplo para el día duro y el suave, pero ninguno para el día medio.

## Objetivo

En Hoy se ve qué comer hoy, comida por comida.

## Alcance

**Incluye:**
- Una tarjeta nueva **«Qué comer hoy»**, debajo de «Qué hacer», con:
  - el tipo de día (duro, medio o suave), calorías y carbohidratos, como los calcula `nutDay()`;
  - proteína (~140 g) y grasa (~65 g), como en Nutrición;
  - el menú de ejemplo de ese tipo de día, comida por comida;
  - en los días sin déficit, el motivo y qué añadir;
  - un enlace a Nutrición.
- Es siempre la comida **de hoy**, también cuando la tarjeta de la sesión ya enseña la de mañana.
- Un menú nuevo para el día medio, visible en Hoy y en Nutrición.
- Los títulos de los menús pasan a ser «Ejemplo · día duro», «Ejemplo · día medio» y «Ejemplo · día suave». Hoy el suave dice «jueves», y la tabla de Nutrición pone el jueves como día medio.
- Los mismos cambios en la app nativa.

**No incluye:**
- Cambiar las calorías, los carbohidratos ni qué días son duros, medios o suaves.
- Varios menús por tipo de día, lista de la compra o registrar lo comido.
- Subir los carbohidratos los dos días antes de una carrera (la regla sigue como texto en Nutrición).
- Mover los menús a Supabase (0051/B2 sigue pendiente).

## Menús (para revisar antes de aprobar)

Los de día duro y suave son los que ya existen. En el duro, la línea «Antes» deja de hablar solo de las series: «1–2 h antes de entrenar: una tostada con miel o una fruta».

**Día medio (nuevo, propuesto):**

| Comida | Qué |
|---|---|
| Desayuno | 60 g de avena con leche, una fruta y 2 huevos |
| Comida | 90 g de arroz o pasta (en crudo), 170 g de pollo, pavo o pescado, ensalada con 1 cucharada de aceite |
| Merienda | Skyr o yogur griego con fruta y un puñado pequeño de frutos secos |
| Cena | 200 g de patata o boniato, 150 g de pescado o carne magra y verduras |

**Día sin déficit (~300 kcal y ~75 g de carbohidratos más):** «Añade unos 60 g de arroz o pasta (en crudo) en la comida y una fruta».

Son ejemplos orientativos: **las cantidades no están calculadas para cuadrar con las calorías y los carbohidratos del día**, ni las de los menús actuales se han comprobado. No es consejo médico ni de un dietista.

## Criterios de aceptación

- [x] CA1 — La tarjeta enseña el menú del tipo de día de hoy, con las mismas calorías y carbohidratos que Nutrición.
- [x] CA2 — Duro, medio y suave tienen cada uno su menú.
- [x] CA3 — En un día sin déficit salen el motivo y qué añadir; en un día con déficit, no.
- [x] CA4 — Con la sesión de hoy hecha, la comida sigue siendo la de hoy. En un día fuera del plan la tarjeta no sale.
- [x] CA5 — La tarjeta lleva el aviso de que es un ejemplo orientativo y no consejo médico, y el enlace abre Nutrición.
- [x] CA6 — Escritorio, móvil a 375 px y tema oscuro, sin errores en la consola ni scroll horizontal.
- [x] CA7 — La app nativa recibe y pinta lo mismo, `paridad.json` está al día, `comprobar.py android` da OK y la app compila.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `ui/nutricion.js`: un menú por tipo (`hard`, `mid`, `easy`) y una función `comidaDeHoy()` sin DOM, que usan el dashboard y la app nativa.
- La tarjeta va en la rejilla de la portada, entre «Qué hacer» y «Próxima carrera» en el móvil.
- Cambia el formato de `datos.json`: suben `VERSION` y `VERSION_DATOS`.
- **Alternativa descartada:** que la tarjeta cambie a la comida de mañana al terminar la sesión. Quedan comidas del día por hacer.

## Riesgos y datos sensibles

- Una dieta es información de salud: se presenta como ejemplo, con aviso. Los menús no llevan datos personales.
- No se tienen en cuenta alergias ni alimentos que no se quieran comer: hay que indicarlo antes de aprobar.
- El título «Hoy» de Nutrición y la nueva tarjeta deben dar los mismos números: ambos salen de `nutDay()`.

## Verificación

- CA1–CA4: pruebas en Node con días de cada tipo, con y sin déficit, y simulaciones en el navegador.
- CA5–CA6: navegador, `comprobar.py dashboard` y `navegador`.
- CA7: `comprobar.py android` y `apk`, y compilación sin instalar.

## Registro de cambios de la spec

- 2026-11-29 — creada en borrador.
- 2026-11-29 — aprobada por el usuario, con el menú propuesto del día medio y sin cambios; en curso.
- 2026-11-29 — detalle de la app nativa: como la comida es la del día de la generación, la tarjeta solo sale ese día.
- 2026-11-29 — cerrada: criterios verificados y backlog revisado. La app nativa se compiló, pero no se instaló ni se vio en un dispositivo.
