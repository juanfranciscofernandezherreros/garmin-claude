# 0063 — Todas las pestañas coherentes con el plan (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** corrección y funcionalidad
- **Afecta a:** `ui/plan.js`, `ui/nutricion.js`, `coach.py`, `build_dashboard.py`, `comprobar.py`, `notas_local.py`, `ui/exportar_app.js`, app nativa, textos del plan en Supabase, reglas
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Parte de lo que dicen las pestañas está escrito en el código y no cambia cuando cambia el plan. Hoy hay contradicciones: el día de una carrera sale con déficit de comida, una semana sin carrera se trata como si la tuviera, hay dos sistemas de fases que no coinciden, el Resumen llama «del miércoles» a sesiones de otro día y la app nativa no tiene color para algunas fases. Además, el programa que abre el dashboard sigue usando el código antiguo hasta que se reinicia.

## Objetivo

Al cambiar el plan, todas las pestañas dicen lo mismo sin tocar el código, y si algo se contradice, se avisa.

## Alcance

**Incluye:**
- **Errores de hoy:** las semanas sin déficit salen de la lista de carreras; la fase de la semana es la que dice el plan; el Resumen usa el día real de la sesión clave; todas las fases tienen color.
- **Una sola fuente:** objetivo de la media, meta de peso, texto «Para qué es este plan», bloques del plan, «Semana tipo» y periodos sin déficit que no son por carrera pasan a los textos del plan en Supabase. Los leen la web, el entrenador y la app nativa. Los límites del calendario y el final de la previsión de peso salen de las semanas y las carreras.
- **Comprobación `coherencia`:** al generar, al servir el dashboard y a mano.
- **Aviso en el dashboard del ordenador** cuando haya contradicciones y cuando el código haya cambiado desde que se abrió el programa.
- **Regla `.claude/rules/coherencia.md`** y su mención en `CLAUDE.md`.

**No incluye:**
- Cambiar automáticamente kilómetros, series, descansos u objetivos. Eso se propone y se aprueba.
- Reiniciar solo el programa del dashboard.
- Compilar o instalar las apps del móvil y del reloj.
- Los menús, las reglas de comida y la tabla km a km de una carrera pasada (backlog).

## Criterios de aceptación

- [x] CA1 — Toda semana con una carrera en la lista del plan sale sin déficit (en Hoy y Nutrición), y ninguna semana sin carrera sale como «semana de carrera». Al añadir o quitar una carrera cambia sin tocar el código.
- [x] CA2 — Plan, Resumen, fichas y app nativa llaman igual a la fase de cada semana; los bloques del plan se presentan como «bloque», no como fase. Todas las fases del plan tienen color.
- [x] CA3 — El título de la sesión clave del Resumen nombra el día en que está en el calendario.
- [x] CA4 — El objetivo de la media, la meta de peso, el texto del objetivo, los bloques, la semana tipo y los periodos sin déficit están una sola vez, en el plan; cambiar uno allí cambia todos los sitios donde aparece, sin tocar el código.
- [x] CA5 — `comprobar.py coherencia` da error, diciendo semana o fecha, cuando: una carrera tiene déficit; los km de los días no suman los de la semana; la tirada larga de la semana no coincide con la del calendario; una fase no tiene color; los bloques tienen huecos o se solapan; un texto del plan nombra una carrera retirada o un objetivo de media distinto del vigente. Con los datos de hoy, tras las correcciones, da OK.
- [x] CA6 — La generación pasa `coherencia` y lo dice; si hay errores, el dashboard se genera igualmente y los enseña.
- [x] CA7 — En el dashboard del ordenador aparece un aviso con las contradicciones, y otro que pide cerrar y volver a abrir el programa cuando el código ha cambiado. Sin problemas, no se ve nada.
- [x] CA8 — Existe la regla `coherencia.md` y `comprobar.py reglas` da OK.
- [x] CA9 — Escritorio y 375 px, claro y oscuro: consola sin errores y sin scroll horizontal. `comprobar.py` (plan, dashboard, navegador, servidor, android, apk, connectiq, specs, docs, reglas) en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Sin déficit:** `nutDay()` mira si la semana tiene carrera en `PL.races`, en lugar de la lista fija `RACEWK`. Cuentan todas las carreras, también las de entrenamiento y las provisionales. Los periodos como Navidad salen de los textos del plan.
- **Fases:** `semanas[].fase` manda. `MACRO`, `FASES_PLAN` y `OBJETIVO_PLAN` de `ui/plan.js`, `OBJETIVO_MEDIA` y `META_PESO` de `coach.py` y `META_NUT` de `ui/nutricion.js` se sustituyen por `textos.objetivo`, `textos.bloques` y `textos.semana_tipo`. `comprobar.py plan` valida su formato. Los datos se cargan en Supabase con `plan_bd.py` antes de cambiar el código que los lee.
- **Coherencia:** una comprobación sobre el plan y los días calculados por `ui/plan.js`, para comprobar lo mismo que se ve. La usan `comprobar.py`, `build_dashboard.py` y `notas_local.py`. No bloquea `plan_bd.py`, porque un cambio de varias semanas pasa por estados intermedios.
- **Código cambiado:** `notas_local.py` guarda la huella de sus ficheros al arrancar y la compara al servir. Descartado: recargar módulos en marcha, por frágil.
- **App nativa:** recibe los mismos textos por `datos.json` (sube el formato a 15). El aviso es solo del programa del ordenador, como el botón de sincronizar (spec 0058).
- Descartado: una regla sin código ni comprobación; no actualiza nada por sí sola.

## Riesgos y datos sensibles

- La meta de peso es un dato personal: pasa a Supabase y no se escribe en specs, changelog ni commits.
- La generación depende de que los textos nuevos existan en el plan: sin ellos se para con un error claro.
- Al derivar las semanas sin déficit cambiará la comida mostrada en alguna semana.
- Mientras no se suba a `main`, el dashboard abierto no cambia; después hay que reiniciar el programa una vez.

## Verificación

- Pruebas de `coherencia` con copias del plan en memoria que rompan cada caso de CA5, sin escribir en Supabase.
- Cambiar en memoria una carrera y un objetivo y comprobar que cambian las pestañas (CA1, CA4).
- Revisión en el navegador de las nueve pestañas.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario, implementada y verificada. La comprobación está en `ui/plan.js` (JavaScript) y el aviso de contradicciones se calcula en el navegador.
