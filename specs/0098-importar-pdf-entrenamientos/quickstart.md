# Comprobación focalizada — Importar PDF mensual

Este quickstart define solo la validación nueva de 0098. No incluye `comprobar.py ci`, la suite general backend/frontend, sincronización, login ni escrituras Garmin reales.

## Preparación segura

- Usar exclusivamente PDFs inventados creados por las pruebas; no poner el plan mensual real en fixtures, argumentos ni logs.
- PostgreSQL de prueba efímero y datos sintéticos si las pruebas del repositorio lo necesitan. Nunca conectarse a la base del dashboard.
- Sustituir Ollama y Garmin por dobles en pruebas. No iniciar sesión en Garmin ni enviar requests fuera del ordenador.
- Para la revisión manual, el servidor local puede usar el modelo local; el PDF también debe ser inventado. No seguir si la configuración intenta usar un endpoint no loopback.

## Pruebas focalizadas que debe añadir la implementación

Desde la raíz, con el Python del `.venv` y `PYTHONPATH=backend`:

```powershell
$env:PYTHONPATH = "backend"
\.venv\Scripts\python.exe -m unittest discover -s backend/tests/unit -p "test_importador_pdf_entrenamientos.py"
\.venv\Scripts\python.exe -m unittest discover -s backend/tests/unit -p "test_publicacion_entrenamiento.py"
\.venv\Scripts\python.exe -m unittest discover -s backend/tests/contract -p "test_api_entrenamientos_pdf.py"
```

Cada comando descubre solo el módulo de 0098 indicado, no ejecuta la suite backend completa. Deben cubrir: PDF multipágina completo y ordenado, PDF sintético con cuadrícula `L M X J V S D`, asociación geométrica celda/fecha incluso con orden de extracción alterado, días de mes vecino, archivo ilegible/dañado/cifrado/límite excedido, evidencia literal, resultado estructurado inválido, usuario ajeno, caducidad, cancelación, doble confirmación, subida/programación simuladas, fallo parcial y timeout ambiguo sin duplicar subida.

Prueba UI focalizada (desde `frontend/`; solo el nuevo fichero Vitest):

```powershell
npm run test -- tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx
```

Debe probar selección individual, resaltado del miércoles sin selección automática, edición, cancelación y resultados de publicación con la API simulada.

## Comprobación visual focalizada

1. Iniciar API y web local con las instrucciones de `CLAUDE.md`, configuración de prueba y servicios simulados; no sincronizar Garmin.
2. Abrir la nueva ruta «Entrenamientos» a escritorio y a 375 px.
3. Cargar un PDF sintético, comprobar que aparecen todas sus sesiones y pasos, elegir miércoles de series, editar la vista previa y cancelar. Verificar que en esta parte del flujo no se llama al adaptador Garmin.
4. Repetir con API simulada y confirmar una sesión; comprobar estado y fecha del resultado.
5. Ejecutar axe únicamente sobre esta página y revisar consola, foco/teclado y desbordamiento horizontal.

El Playwright focalizado se ejecuta con el patrón `npm run test:e2e -- tests/e2e/entrenamientos-pdf.spec.ts`. Los pasos 1–5 se realizan en navegador local de prueba; no usar Garmin real. Si no se puede aislar la base, Ollama o el cliente Garmin, se detiene la prueba y se informa, sin apuntar a recursos reales.

## Contrato y tipos

Después de añadir los endpoints, generar `docs/openapi-v1.json` con el procedimiento existente y comprobar la generación del cliente TypeScript para la nueva ruta. Esto valida el contrato de 0098; no es la batería general de tests.

## Resultado que debe registrar Claude

Informe separado por pruebas unitarias, API, UI, axe y revisión visual; incluir comando ejecutado, resultado real y fallos. No declarar aprobada la suite general ni resultados de Garmin real.
