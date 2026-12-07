# Investigación de la spec 0086

## Decisión: reutilizar comprobaciones existentes

`comprobar.py ci`, `transferencia` y `git` ya proporcionan validaciones deterministas. La auditoría añadirá solo la validación específica del informe y del commit, evitando duplicar pruebas.

## Decisión: informe Markdown versionado

Un informe Markdown permite revisión humana, evidencia compacta y compatibilidad con el handoff. Se validará con un comando determinista y se rechazará si el commit auditado queda obsoleto.

## Decisión: ciclos limitados

Se permiten dos ciclos de corrección y una verificación final. Superar el límite produce `BLOQUEADA` y requiere decisión del propietario.

## Alternativas descartadas

- Base de datos de auditorías: innecesaria y aumenta superficie de privacidad.
- Nuevo sistema de transferencia: duplicaría `handoff.md`.
- Orquestación o selección automática de modelos: fuera de alcance.
