# Lista de comprobación de calidad de la especificación: La comprobación de reglas no mira las copias de trabajo

**Objetivo**: validar que la especificación está completa y bien hecha antes de planificar
**Creada**: 2026-12-06
**Cambio**: [spec.md](../spec.md)

## Calidad del contenido

- [x] Sin detalles de implementación (lenguajes, frameworks, APIs)
- [x] Centrada en el valor para el usuario y el proyecto
- [x] Escrita para quien no programa
- [x] Todas las secciones obligatorias completas

## Requisitos completos

- [x] No quedan marcas [NEEDS CLARIFICATION]
- [x] Los requisitos se pueden probar y no son ambiguos
- [x] Los criterios de éxito son medibles
- [x] Los criterios de éxito no dependen de la tecnología
- [x] Todos los escenarios de aceptación están definidos
- [x] Los casos límite están identificados
- [x] El alcance está acotado
- [x] Dependencias y supuestos identificados

## Listo para planificar

- [x] Cada requisito funcional tiene criterios de aceptación claros
- [x] Los escenarios cubren los flujos principales
- [x] El cambio cumple los resultados medibles de los criterios de éxito
- [x] No se cuelan detalles de implementación en la especificación

## Notas

- La spec nombra rutas (`.claude/worktrees/`) y la comprobación de reglas porque son el objeto del cambio, no la forma de hacerlo; la petición del usuario citaba `_ficheros()`, que se deja para el plan.
- Los criterios de éxito usan recuentos de errores y ficheros, comprobables sin saber cómo está hecho.
