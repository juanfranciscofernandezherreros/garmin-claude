---
paths:
  - "backend/app/domain/calculations/resumen.py"
---

# Reglas para el Resumen del entrenador

- Textos en **español**, en segunda persona («apunta a 7–7,5 h»).
- Sin alarmismo ni diagnósticos médicos. Si una métrica sugiere algo grave, el texto recomienda consultar a un profesional.
- Cifras redondeadas como el resto del Resumen: km con uno o cero decimales, pulsaciones enteras.
- Decimales con coma: usa `_n(x, d)` en lugar de `f"{x:.1f}"` (spec 0009).
- Cada aviso tiene la forma `[icono, título, texto]` y entra en `good`, `watch` o `info`. Un aviso en `watch` cuenta para el veredicto.
- Cualquier umbral nuevo o cambiado se documenta en `ARQUITECTURA.md` §5.3.
- Antes de cerrar un cambio, regenera y comprueba que el veredicto y los avisos tienen sentido.
- No dejes textos en inglés en el Resumen.
