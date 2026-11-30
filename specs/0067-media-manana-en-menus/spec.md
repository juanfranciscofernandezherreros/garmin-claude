# 0067 — Media mañana en los menús de ejemplo (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad
- **Afecta a:** `ui/nutricion.js` (`MENUS_NUT`); pestañas Nutrición y Hoy (dashboard, APK y app nativa, que lo leen de los datos)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los menús de ejemplo de los tres tipos de día pasan del desayuno a la comida sin nada entre medias. El usuario quiere una media mañana.

## Objetivo

Cada menú de ejemplo (día duro, medio y suave) tiene una línea «Media mañana» entre el desayuno y la comida, en Nutrición y en la tarjeta de comida de Hoy.

## Alcance

**Incluye:**
- Una entrada «Media mañana» en cada uno de los tres menús de `MENUS_NUT`:
  - Día duro: una fruta y un yogur natural, o una tostada pequeña con pavo.
  - Día medio: una fruta y un café con leche, o un yogur natural.
  - Día suave: una fruta o un puñado pequeño de frutos secos.

**No incluye:**
- Cambiar las calorías, los macros ni las reglas de cada tipo de día.
- La agenda de comidas (ya tiene «Media mañana»).

## Criterios de aceptación

- [x] CA1 — Los tres menús de ejemplo de Nutrición muestran «Media mañana» justo después de «Desayuno».
- [x] CA2 — La tarjeta de comida de Hoy la muestra también.
- [x] CA3 — `build_dashboard.py` da `dashboard: OK`, `navegador: OK` y `coherencia: OK`; a 375 px, sin scroll horizontal.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

Se añade `['Media mañana','…']` como segundo elemento de cada menú en `MENUS_NUT` de `ui/nutricion.js`. El dashboard, la APK y la app nativa (vía `datos.json`) ya pintan la lista que haya, sin cambios en Kotlin.

## Riesgos y datos sensibles

Ninguno: textos orientativos, sin datos personales. El aviso «cantidades orientativas» sigue aplicando.

## Verificación

Regenerar con `build_dashboard.py` (sin sincronizar) y revisar Nutrición y Hoy en escritorio y a 375 px.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario e implementada.
