# Evidencia de CI remota — 0096

Consultada el 2026-12-11 en GitHub. [PR #75](https://github.com/juanfranciscofernandezherreros/garmin-claude/pull/75), abierta contra main. Head al consultar: `d02207495770bca457cc5ea44d6e8aba18acdc1e`. [CI 48745163378](https://github.com/juanfranciscofernandezherreros/garmin-claude/actions/runs/48745163378), completed/success; [job calidad obligatoria 149846989567](https://github.com/juanfranciscofernandezherreros/garmin-claude/actions/runs/48745163378/job/149846989567), success. El workflow .github/workflows/ci.yml ejecuta python comprobar.py ci en «Matriz de CI».

| Paso | Resultado registrado |
|---|---|
| Matriz de CI | success |
| Web · contrato, tipos, estilo y pruebas (api:check, typecheck, lint, format:check, test) | success |
| Web · compilación conectada | success |
| Web · navegador y accesibilidad | success |
| Web · vulnerabilidades de dependencias publicadas | success |

No cambia pasada local histórica 18/19, decisión del propietario ni A-001/A-002. Es evidencia nueva de ejecución completa automática en Ubuntu, asociada al head indicado de PR, no una prueba local ejecutada por este agente. El workflow usa checkout de pull_request; no afirmar SHA de checkout idéntico al head sin comprobarlo. No se ha ordenado repetir CI local. Tras adiciones documentales, revisar check de nueva cabeza y vigencia del informe antes de cerrar. No se ha ejecutado comprobar.py auditoria ni transferencia en copia real.
