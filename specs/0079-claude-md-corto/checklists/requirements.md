# Lista de comprobación de calidad de la especificación: CLAUDE.md corto como memoria técnica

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

- La spec nombra ficheros (`CLAUDE.md`, reglas, constitución) y comandos de Git porque son el objeto del cambio: la política de Git es el producto.
- Los tres choques (contenido que sale, quién manda, estado del producto) los decidió el usuario tras ver el borrador.
- Los criterios de éxito se comprueban leyendo los ficheros, con `comprobar.py` y con el propio historial de la rama.
