# Tareas: Integración continua y calidad automática

**Rama**: `feature/0085-ci-calidad-automatica`

## Fase 1: Preparación e inventario

- [X] T001 Revisar todas las entradas actuales de `comprobar.py` y clasificarlas como obligatorias, opcionales u omitidas para CI.
- [X] T002 Fijar versiones de Python/Node y dependencias mínimas reproducibles para el runner en `research.md` y los ficheros de soporte.
- [X] T003 Definir el contrato de resultados `OK`, `ERROR` y `OMITIDA`, la obligatoriedad y el nombre estable `CI / calidad obligatoria`.

## Fase 2: Matriz local unificada

- [X] T004 Implementar `comprobar.py ci` reutilizando las funciones existentes sin duplicar pruebas.
- [X] T005 Añadir clasificación de pruebas, motivos de omisión y código de salida global.
- [X] T006 Añadir pruebas sintéticas de fallo y omisión obligatoria sin modificar el entorno real.

## Fase 3: Workflow GitHub Actions

- [ ] T007 Crear `.github/workflows/ci.yml` para `pull_request` contra `main` y `workflow_dispatch`.
- [ ] T008 Configurar Python/Node controlados, instalación reproducible, `permissions: contents: read` y `concurrency` con cancelación.
- [ ] T009 Ejecutar `comprobar.py ci` desde el workflow y publicar el resumen en `$GITHUB_STEP_SUMMARY`.
- [ ] T010 Hacer que el job falle ante pruebas obligatorias fallidas u omitidas y exponga el check estable.

## Fase 4: Seguridad y pruebas aisladas

- [X] T011 Ejecutar las pruebas Git y transferencia en repositorios temporales sin remoto con escritura.
- [X] T012 Verificar ausencia de acceso a `.env`, `.garmin_tokens`, `data/`, Garmin y Supabase.
- [ ] T013 Probar una PR válida, una prueba fallida y una omisión obligatoria, registrando resultados sin marcar lo no ejecutado.
- [ ] T014 Confirmar cancelación de ejecuciones obsoletas y ausencia de modificaciones en `main`, ramas y etiquetas reales.

## Fase 5: Documentación y cierre

- [ ] T015 Actualizar `README.md`, `ARQUITECTURA.md`, `docs/fuente/` y `docs/criterios.md` con el flujo CI y el check.
- [ ] T016 Ejecutar comprobaciones finales (`coherencia`, `docs`, `specs`, `git`) y regenerar documentación aplicable.
- [ ] T017 Validar los criterios de éxito, dejar el ruleset sin cambios, cerrar la spec y crear el commit final.

## Dependencias

T001–T003 → T004–T006 → T007–T010 → T011–T014 → T015–T017.

## Estrategia

Matriz local primero; workflow después; pruebas negativas y seguridad antes del cierre. No se incorporan agentes, MCP, despliegues ni cambios funcionales del dashboard.
