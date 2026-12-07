# Guía de validación de la spec 0087

## Prerrequisitos

- Ejecutar desde `C:\Develop\garmin-claude\.claude\worktrees\angry-fermat-f44195`.
- Usar `C:\Develop\garmin-claude\.venv\Scripts\python.exe` para Python.
- No sincronizar Garmin ni abrir Supabase; generar datos ficticios o usar el fixture local existente.
- Servir el dashboard localmente y abrirlo en un navegador de escritorio y en una ventana de 375 px.

## Validación por fase

### P1: legibilidad, gráficos y navegación

1. Generar el HTML sin sincronizar.
2. Ejecutar la comprobación de navegador en tema claro y oscuro, en escritorio y 375 px, sobre las diez pestañas.
3. Confirmar que no hay texto por debajo de 12 px, que el contraste cumple AA, que la pestaña activa se identifica y que Hoy, Agenda, Plan y Resumen están a un toque.
4. Revisar Peso y Forma: una escala por magnitud, fechas coherentes, atípicos señalados y ejes plausibles.

### P2: sistema visual, contenido y estados

1. Comprobar que los tokens aparecen una sola vez por tema y que no quedan colores hexadecimales fuera del sistema.
2. Revisar iconos SVG, nombres de actividad en español, estados vacío/error y ausencia de repeticiones en Hoy, Resumen y Agenda.
3. A 375 px, confirmar que tablas y tarjetas no tienen scroll interior y que el contenido secundario se despliega.
4. Si se retira o fusiona contenido, verificar la entrada correspondiente en `android/paridad.json`.

### P3: acabado

1. Cambiar entre pestañas largas y cortas y comprobar que la cabecera no salta.
2. Revisar rejillas, botón de sincronización, barra inferior, selector de tema y zonas táctiles de 44 × 44 px.
3. Revisar textos, calendarios, leyendas y pie en las diez pestañas.

## Comprobaciones de cierre

```powershell
C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py coherencia
C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py specs
C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py navegador
```

La generación, el navegador y la consola deben quedar en OK. Las pruebas que no puedan ejecutarse por falta de datos o herramientas se registran como omitidas con motivo, nunca como superadas. No se deben guardar textos, valores de salud, peso, fechas ni ritmos concretos en los artefactos.

## Resultados registrados (solo recuentos agregados, sin textos ni valores)

`comprobar.py navegador` mide la matriz de 4 vistas (escritorio y 375 px, claro y oscuro) × 10 pestañas. Dashboard generado sin sincronizar con los datos del día.

| Momento | Errores | Contraste AA | Texto < 12 px | Tamaños de letra | Pendiente |
|---|---|---|---|---|---|
| Línea base (antes de T004) | 91 | fallos en 8 pestañas (peor 1,9:1) | en las 10 pestañas (mínimo 9 px) | 25 | — |
| Historia 1 cerrada (T008–T010) | 26 | 0 | 0 | 6 | zonas táctiles, lo fijo en Actividad, tablas y scroll interior (historias 3, 5 y 6) |
| Cierre (T033–T034) | 0 | 0 | 0 | 6 | — |

Al cierre, además: zonas táctiles < 44 px, lo fijo > 15 %, tablas con scroll horizontal, tarjetas con scroll interior, gráficos sin descripción o leyenda, emojis visibles y tipos en inglés, todos en 0 en las 4 vistas. Con el programa local de la rama, consola sin errores en escritorio y a 375 px. Altura a 375 px frente a la revisión: Nutrición −50 %, Plan −42 %, Forma −37 %. En estilos y `ui/*.js`, 0 colores hexadecimales fuera de los tokens y de `PALETA`, 3 radios y 2 sombras.
