# Cómo comprobarlo: Comparar entrenamientos (spec 0081)

## Lógica

```powershell
.\.venv\Scripts\python.exe comprobar.py comparar
```

Resultado esperado: OK, con los casos de [data-model.md](data-model.md): 6:00 → 5:30 min/km da −30 s/km y −8,33 % en verde; referencia a cero da porcentaje «—»; un valor que falta da «Sin datos»; Ciclismo frente a Carrera da «no comparables»; distancias muy distintas dan aviso de cautela y ritmo y FC en neutro; el resumen solo nombra métricas de la comparación.

## Generación y comprobaciones

```powershell
.\.venv\Scripts\python.exe build_dashboard.py
```

Sin sincronizar. Resultado esperado: dashboard, navegador y servidor en OK. Después: `comprobar.py specs`, `android` (aviso por las tarjetas «pendiente», sin errores), `docs`, `reglas` y `coherencia` en OK.

## Navegador (escritorio y 375 px, claro y oscuro)

1. Pestaña **Actividad** → «Comparar entrenamientos».
2. Marcar dos carreras de distancia parecida → «Comparar»: tabla con valores, diferencias, porcentajes y barras; los valores coinciden con el detalle de cada actividad.
3. Tocar una actividad de otro deporte tras marcar una carrera: aviso «no son comparables», no se marca.
4. Comparar dos carreras de distancia muy distinta: aviso de cautela; ritmo y FC en neutro.
5. «Copiar para Claude»: aviso de copiado (o el texto para copiar a mano); el texto no lleva nombre, fecha exacta ni lugar.
6. «← Volver» y repetir 10 comparaciones sin recargar.
7. Filtrar por un tipo con una sola actividad: aviso de que hacen falta dos.
8. Consola sin errores; a 375 px sin scroll horizontal.
