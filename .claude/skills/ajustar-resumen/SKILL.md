---
name: ajustar-resumen
description: Cambia los umbrales, textos o reglas del Resumen del entrenador (coach.py) y comprueba cómo afectan al veredicto, a los avisos y a los consejos. Úsalo cuando el usuario quiera que el entrenador sea más exigente o más suave, cambie un umbral o añada una regla nueva.
---

# Ajustar el Resumen

## Dónde está la lógica

Todo el Resumen está en `coach.py`, función `coach(rows, det, plan, today, lthr)`. El HTML solo lo pinta con `renderRs()`.

Antes de tocar nada, lee la sección 5 de [ARQUITECTURA.md](../../../ARQUITECTURA.md): tiene la tabla de umbrales y la estructura de la salida.

## Cómo funciona un aviso

Cada regla hace lo mismo: mira una métrica, la compara con un umbral y añade una entrada a una de tres listas:

- `good`: lo que va bien.
- `watch`: avisos. Cuentan para el veredicto.
- `info`: datos informativos. No cuentan para el veredicto.

El veredicto sale del número de avisos: 0–1 «En buen camino», 2–3 «Bien, con cosas que ajustar», 4 o más «Toca reajustar». Un cambio en una regla puede cambiar el veredicto de todos los días, así que siempre hay que comprobarlo.

## Pasos

1. **Identifica la regla:** busca su título o su icono en `coach.py` (`Grep` sobre el texto del aviso).
2. **Propón el cambio al usuario** con el valor actual y el nuevo, y explica qué cambia en el veredicto. Espera su confirmación si el cambio es grande.
3. **Aplica el cambio** en `coach.py`. Mantén el mismo formato de entrada: `[icono, título, texto]`.
4. **Regenera el dashboard** con el skill `actualizar-dashboard` (solo generación). Si `coach()` falla, `build_dashboard.py` avisa con «no se pudo generar el resumen» y deja el Resumen vacío: busca el error antes de dar nada por bueno.
5. **Comprueba la pestaña Resumen** con el skill `verificar-dashboard`. Lee el veredicto y los avisos, y confirma que el texto tiene sentido.
6. **Documenta** el umbral nuevo en la sección 5.3 de `ARQUITECTURA.md`.

## Reglas de texto

- Consejos concretos y accionables, en segunda persona («apunta a 7–7,5 h»).
- Sin alarmismo médico. Si una métrica sugiere algo grave, el texto recomienda consultar a un profesional y no diagnostica.
- Números redondeados como los del resto del Resumen (km con un decimal o entero, pulsaciones enteras).

## No hacer

- No cambies umbrales sin decirle al usuario en qué se nota.
- No dejes textos en inglés en el Resumen.
- No pegues en el chat valores concretos de peso o salud más allá de lo necesario para explicar el cambio.
