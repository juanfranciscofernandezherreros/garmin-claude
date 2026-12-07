# Plan de implementación: Integración continua y calidad automática

**Carpeta**: `specs/0085-ci-calidad-automatica/` | **Spec**: [spec.md](spec.md)

**Estado del plan**: aprobado por el propietario el 2026-12-07.

## Resumen

Añadir una matriz de validación común mediante `comprobar.py ci` y un workflow de GitHub Actions que la ejecute en Pull Requests contra `main` y manualmente. La matriz reutilizará las comprobaciones existentes, clasificará cada resultado y fallará ante cualquier prueba obligatoria fallida u omitida.

## Contexto técnico

- **Runner CI**: Ubuntu gestionado por GitHub Actions.
- **Versiones**: Python 3.14 y Node.js 22, fijadas en el workflow y documentadas para el entorno Windows.
- **Entrada local**: `comprobar.py ci [opciones]`.
- **Workflow**: `.github/workflows/ci.yml`, eventos `pull_request` y `workflow_dispatch`.
- **Resumen**: `$GITHUB_STEP_SUMMARY`, con tablas de superadas, fallidas y omitidas.
- **Permisos**: `contents: read`; sin escritura de ramas, etiquetas o PR.
- **Concurrencia**: grupo por workflow y número de PR, con cancelación de ejecuciones anteriores.

## Diseño

### Matriz única

Definir una colección declarativa de comprobaciones con identificador, comando, obligatoriedad y compatibilidad de entorno. `comprobar.py ci` ejecutará cada entrada, capturará código de salida y emitirá un resultado estructurado. El workflow invocará esa misma entrada, sin duplicar la lista.

Comprobaciones obligatorias iniciales: sintaxis Python, sintaxis JavaScript, `specs`, `reglas`, `docs`, `comparar`, `entrenamientos`, `servidor`, coherencia sin datos reales y pruebas aisladas de transferencia. Las comprobaciones dependientes de Windows, navegador, Garmin, Supabase o toolchains específicos se clasificarán como opcionales u omitidas con motivo explícito.

### Resultado y salida

El comando devolverá cero solo si todas las comprobaciones obligatorias están en `OK`. Una prueba omitida será aceptable únicamente si está declarada como opcional; una omisión obligatoria hará fallar el comando. Se conservará el detalle en consola y se añadirá un resumen de GitHub desde el workflow.

### Pruebas aisladas

Las pruebas Git y transferencia crearán repositorios temporales bajo el directorio temporal del runner, usarán identidades ficticias y no tendrán remoto con escritura. Se comprobará que `main`, ramas y etiquetas reales no se modifican.

### Dependencias

Se revisará la posibilidad de fijar dependencias en un fichero mínimo para CI. No se instalará el paquete completo de Garmin ni se configurará Supabase. Node se usará solo para las pruebas JavaScript existentes.

## Comprobación de la constitución

| Principio | Evaluación |
|---|---|
| I. La media maratón manda | Cumple: no modifica entrenamiento ni lógica deportiva. |
| II. Privacidad | Cumple: sin credenciales, datos reales, Garmin ni Supabase. |
| III. Decide el usuario | Cumple: CI verifica; el propietario conserva autorización de publicación y merge. |
| IV. En español | Cumple: documentación, mensajes y resultados del proyecto siguen en español. |
| V–VI. Fuente única e interfaz | Cumple: reutiliza comprobaciones y no altera dashboard ni apps. |
| VII. Verificado y documentado | Cumple: resultados diferenciados y resumen consultable. |
| VIII. Git | Cumple: permisos mínimos, repositorios temporales y sin publicación automática. |
| IX. Colaboración | Cumple: Codex y Claude invocan la misma matriz local/CI. |

## Fases

1. **Matriz local**: diseñar resultados, opciones, dependencias y separación de obligatorias/omitidas.
2. **Comando CI local**: implementar `comprobar.py ci` y pruebas de fallo/omisión.
3. **Workflow**: crear `.github/workflows/ci.yml`, entorno, permisos, concurrencia y resumen.
4. **Pruebas aisladas**: Git, transferencia, privacidad y no modificación de repositorios reales.
5. **Documentación y check**: README, arquitectura, criterios y nombre estable del check.
6. **Cierre**: comprobaciones finales y preparación para seleccionar el check en el ruleset, sin modificarlo.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Una prueba local depende accidentalmente de credenciales | Bloquear lectura de rutas sensibles y usar datos ficticios. |
| Diferencias entre Windows y Ubuntu | Declarar compatibilidad por prueba y fallar omisiones obligatorias. |
| El workflow duplica la matriz | Un único comando `comprobar.py ci` como fuente de ejecución. |
| GitHub Actions modifica el repositorio | `permissions: contents: read` y repositorios temporales sin remoto de escritura. |
| Un check verde oculta pruebas omitidas | Omitida obligatoria equivale a fallo y aparece en el resumen. |

## Verificación

- Ejecutar `comprobar.py ci` localmente en un entorno limpio.
- Forzar una prueba fallida y una omisión obligatoria, comprobando códigos distintos de cero.
- Ejecutar el workflow mediante PR de prueba y `workflow_dispatch`.
- Confirmar el resumen de GitHub y el nombre estable del check.
- Ejecutar `comprobar.py specs`, `docs` y `git` antes del cierre.

## Puerta de salida

El plan queda listo para aprobación del propietario. Tras aprobarlo se generarán `tasks.md`, `research.md`, `quickstart.md` y `analysis.md`.
