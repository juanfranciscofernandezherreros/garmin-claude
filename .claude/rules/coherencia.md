# Coherencia entre pestañas

Se aplica siempre (spec 0063). Después de cambiar el **plan, las carreras, el objetivo o la interfaz**, todas las pestañas tienen que decir lo mismo.

## Un solo sitio para cada dato

- **Carreras:** la sección `carreras` del plan. De ahí salen las semanas sin déficit; no escribas números de semana ni fechas de carreras en el código.
- **Objetivo y meta de peso:** `textos.objetivo`. En los textos del plan usa los huecos `{objetivo_media}`, `{ritmo_media}`, `{peso_meta}` y `{peso_limite}`; no copies los valores.
- **Fase de una semana:** `semanas[].fase`. Los tramos largos son `textos.bloques` y se llaman «bloque».
- **Semana tipo y periodos sin déficit:** `textos.semana_tipo` y `textos.sin_deficit`.
- Al **quitar una carrera**, añade su nombre a `textos.objetivo.retiradas` para que se avise si algún texto la sigue nombrando.
- Al cambiar la fecha de la tirada que decide el objetivo, cambia `textos.objetivo.revision`.

- **Artículos:** `textos.articulos`. Las fechas van en bloques «fechas», que las sacan del calendario; no las escribas a mano en el texto. Si cambia cómo se entrena (series, ritmos, reparto), revisa los artículos.

## Al terminar cualquier cambio

1. Pasa `comprobar.py coherencia`. En un cambio de varios pasos, al final.
2. Regenera con `backend\app\cli\generar_dashboard.py` (**sin sincronizar Garmin**). La generación también la pasa y la enseña.
3. Revisa en el navegador las pestañas a las que afecte: **Hoy, Resumen, Agenda, Forma, Actividad, Plan, Artículos, Nutrición, Notas y Peso**. La comprobación no ve todo: lee los textos.
4. Si has tocado código, el programa del dashboard del usuario hay que reiniciarlo (enseña un aviso). Comprueba que lo que se ve es lo nuevo.

**No des el cambio por terminado si hay contradicciones.** Si no puedes resolver una, dilo.

## Lo que no se ajusta solo

Esta regla alinea lo que **se enseña**. Los kilómetros, las series, los descansos y los objetivos no se cambian por tu cuenta: se proponen y los aprueba el usuario.

## Ampliar la comprobación

La comprobación es `coherencia()` de `ui/plan.js` y, desde la spec 0089, el aviso de la página sale de su traslado en `backend/app/domain/calculations/coherencia.py`: los casos nuevos van en los dos. Si aparece una contradicción que no detecta, corrígela y propón añadir el caso (con su spec).
