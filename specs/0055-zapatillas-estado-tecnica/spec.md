# 0055 — Zapatillas, estado de entrenamiento y técnica de carrera (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** funcionalidad
- **Afecta a:** `garmin_sync.py`, `datos_dashboard.py`, pestaña Forma y ficha de actividad (`build_dashboard.py`, `ui/forma.js`, `ui/actividad.js`), `ui/exportar_app.js`, `android/` y documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La cuenta de Garmin tiene los kilómetros de las zapatillas, el estado de entrenamiento y el equilibrio de carga, y el dashboard no los muestra. La técnica de carrera ya está guardada y tampoco se ve.

## Objetivo

Saber cuándo toca cambiar las zapatillas, cómo evoluciona el entrenamiento según Garmin y cómo se ha corrido en cada actividad.

## Alcance

**Incluye:**
1. **Zapatillas** (tarjeta en Forma): por cada par en uso, nombre, kilómetros, número de actividades y, si en Garmin tiene un límite, la barra de uso con aviso **desde el 80 %** y otro al llegar al 100 %. Sin límite en Garmin, solo los kilómetros.
2. **Estado de entrenamiento** (tarjeta en Forma): estado, tendencia de forma y carga reciente, con **la fecha del dato**. Se usa el último día con datos de los últimos 7.
3. **Equilibrio de carga** (tarjeta en Forma): carga aeróbica baja, aeróbica alta y anaeróbica de las últimas 4 semanas, cada una frente a su rango objetivo, con la fecha.
4. **Técnica de carrera** (ficha de cada actividad): longitud de zancada, tiempo de contacto con el suelo, oscilación vertical y relación vertical. Solo los que tenga esa actividad.
- La sincronización pide las zapatillas y el estado de entrenamiento. Si una de esas peticiones falla o llega vacía, se conserva lo último guardado.
- Lo mismo en la app nativa.

**No incluye:**
- Cambiar nada en Garmin: **solo se lee**. No se tocan las zapatillas ni se usa `scripts/material/`.
- Avisos en Hoy, cambios en el Resumen del entrenador (`coach.py`) o en la recomendación de recuperación.
- Guardar el historial del estado de entrenamiento ni gráficas de evolución.
- Retirar zapatillas ya no usadas, potencia, récords de Garmin, zonas de pulso, siestas, hidratación y edad física (ver [backlog.md](backlog.md)).

## Criterios de aceptación

- [x] CA1 — La sincronización guarda zapatillas y estado de entrenamiento usando solo consultas de lectura a Garmin.
- [x] CA2 — Si falla o llega vacía una de las dos, se conserva lo anterior y el resto de la sincronización termina bien.
- [x] CA3 — Cada par muestra sus kilómetros; con límite, el aviso sale desde el 80 % y cambia al 100 %; sin límite no hay barra ni aviso.
- [x] CA4 — El estado y el equilibrio de carga muestran la fecha del dato. Si no es de hoy se ve claramente; sin datos, la tarjeta lo dice.
- [x] CA5 — Los textos de Garmin salen en español. Un código no conocido se muestra como «Sin traducción» con el código, sin inventar su significado.
- [x] CA6 — La ficha de una actividad con datos de técnica los muestra con sus unidades; sin ellos, no aparece nada vacío.
- [x] CA7 — Escritorio, móvil a 375 px y tema oscuro, sin errores en la consola ni scroll horizontal.
- [x] CA8 — La app nativa tiene lo mismo, `paridad.json` está al día, `comprobar.py android` da OK y la app compila.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Dos métricas nuevas en `garmin.metricas` (`material` y `estado_entrenamiento`); **sin cambios en el esquema**. La huella de `notas_local.py` ya mira esa tabla.
- Se guarda solo lo que se muestra, sin identificadores de dispositivo ni de cuenta.
- Los cálculos van sin DOM en `ui/forma.js` y `ui/actividad.js`, para que la web y la app den lo mismo.
- La técnica sale de campos que ya están en cada actividad: no hay peticiones nuevas.
- Antes de escribir las traducciones y las unidades se comprueban contra la respuesta real y la documentación de la librería.
- **Alternativa descartada:** poner el estado en el Resumen. Mezclaría la valoración de Garmin con la de `coach.py`, que pueden no coincidir.

## Riesgos y datos sensibles

- Son datos personales: se guardan en Supabase como el resto y no aparecen en specs, registros ni pruebas.
- La API de Garmin no es oficial: puede cambiar la forma de las respuestas. Un cambio no debe romper la sincronización ni el dashboard.
- El estado de entrenamiento de hoy puede llegar vacío; por eso va con fecha.
- El límite de las zapatillas es el que esté puesto en Garmin; el dashboard no propone otro.
- Más peticiones a Garmin por sincronización: se mantiene la pausa de 0,3 s.

## Verificación

- CA1–CA2: pruebas con una API simulada y una sincronización real.
- CA3–CA6: pruebas en Node con datos inventados y revisión en el navegador.
- CA7: navegador, `comprobar.py dashboard` y `navegador`.
- CA8: `comprobar.py android` y `apk`, y compilación sin instalar.

## Registro de cambios de la spec

- 2026-11-29 — creada en borrador.
- 2026-11-29 — aprobada por el usuario; en curso.
- 2026-11-29 — ajuste de diseño, mismo alcance: son tres métricas (el equilibrio va aparte como `equilibrio_carga`) para que cada una se conserve por separado.
- 2026-11-29 — traducciones: la librería no documenta los códigos. Solo `PRODUCTIVE`, `BALANCED` y `OPTIMAL` se han visto en respuestas reales; el resto son los nombres habituales de Garmin, sin verificar. La tendencia de forma llega como número sin documentar y, por CA5, se muestra como «Sin traducción».
- 2026-11-29 — cerrada: criterios verificados y backlog revisado. La app nativa se compiló, pero no se instaló ni se vio en un dispositivo.
