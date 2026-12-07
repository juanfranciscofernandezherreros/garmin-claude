# Guía de validación de la auditoría 0086

1. Crear una copia temporal del repositorio y un cambio deliberadamente defectuoso.
2. Preparar `handoff.md` con el commit completo y un informe `audit.md` con las comprobaciones ejecutadas.
3. Ejecutar:

```powershell
.\.venv\Scripts\python.exe comprobar.py auditoria specs/0086-auditoria-independiente/audit.md
.\.venv\Scripts\python.exe comprobar.py ci
```

4. Comprobar que un P0/P1 devuelve error y veredicto `BLOQUEADA`.
5. Corregir el defecto en la copia, generar un nuevo commit e informe y repetir la auditoría.
6. Cambiar el commit sin actualizar el informe y comprobar que la auditoría se rechaza como obsoleta.

Las pruebas Git se ejecutan únicamente en la copia temporal. No se usan credenciales, Garmin Connect, Supabase de producción ni datos reales.

## Pedir una auditoría con el handoff de la 0084

No hay otro sistema de transferencia ni campos nuevos en `handoff.md`. Claude Code deja la implementación commiteada y actualiza el handoff de la spec: `Agente emisor: Claude Code`, `Agente receptor: Codex`, `Estado: verificación`, `Fase completada`, `Commit base` y `Comprobaciones`. Codex lo valida con `comprobar.py transferencia` y audita. Los datos propios de la auditoría (commit auditado, veredicto, hallazgos, ciclos) van solo en `audit.md`.

`comprobar.py auditoria <audit.md> [commit]` comprueba contra `HEAD` o contra el commit que se le dé, y sale con 0 solo si el informe es válido, vigente y aprueba.

## Escenarios

Todos se ejecutan en un repositorio temporal con `python specs/0086-auditoria-independiente/pruebas_auditoria.py`, que `comprobar.py ci` incluye.

| Escenario | Pasos | Resultado esperado |
|---|---|---|
| Defecto deliberado | Una función de media que deja de dividir; informe con un P1 y su evidencia | Salida 1, `BLOQUEADA` |
| Corrección y reauditoría | Corregir, commit nuevo, informe con `Commit anterior`, ciclo 1 y el hallazgo `corregido` | Salida 0 |
| Auditoría obsoleta | Cambiar un fichero (confirmado o no) sin nueva auditoría, aunque después se deshaga | Salida 1, «informe obsoleto» |
| Versionar el informe | Commits que solo tocan `audit.md` y `handoff.md` | Siguen en salida 0 |
| Límite de ciclos | Ciclo 2, verificación final y el bloqueo sigue | Salida 1, decide el propietario; 3 ciclos se rechazan |

Las pruebas validan el **informe**, con informes inventados. Que Codex encuentre el defecto en una sesión nueva es una prueba aparte, pendiente (0086/P4).

## Resultado de las comprobaciones de T024 (2026-12-07)

| Resultado | Comprobaciones |
|---|---|
| Obligatorias superadas | `ci` 13/13 (sintaxis de Python y JavaScript, `specs`, `reglas`, `docs`, `git`, `comparar`, `entrenamientos`, `servidor`, `coherencia` ficticia, `transferencia`, `contrato-ci`, `auditoria`); `transferencia` del handoff; `git`; `specs`; `docs` |
| Obligatorias fallidas | ninguna |
| Otras superadas | `pruebas_auditoria.py` (41 casos), `pruebas_ci.py`, `coherencia` con el plan real (carpeta principal, solo lectura) |
| Omitidas | `dashboard` (necesita el HTML generado), `plan` (Supabase), `navegador` (HTML y navegador), `apk`, `android` y `connectiq` (datos del usuario) |
| No ejecutadas | CI en GitHub (no hay push); auditoría real de Codex (0086/P4); `comprobar.py auditoria` sobre un informe real, porque todavía no hay ninguno: solo la plantilla, que se rechaza como debe |
