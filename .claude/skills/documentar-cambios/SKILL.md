---
name: documentar-cambios
description: Actualiza ARQUITECTURA.md y el README después de cualquier cambio de código, plan, pestaña, regla del entrenador o tarea programada. Úsalo siempre que se modifique el proyecto.
---

# Documentar cambios

## Regla

Este proyecto se documenta **siempre**. Cada cambio se refleja en `ARQUITECTURA.md` en la misma sesión, no al final ni «más tarde».

## Qué mirar según el cambio

| Si cambias… | Actualiza en `ARQUITECTURA.md` |
|---|---|
| Un fichero nuevo o uno eliminado | §2 Inventario |
| Un campo de `rows`, `DET` o `PL` | §4 Generación y tabla de posiciones (§4.1) |
| Un umbral o una regla de `coach.py` | §5 Motor del Resumen |
| El plan (semana tipo, tipos de día, sesiones) | §6 Plan de entrenamiento |
| Una pestaña, un componente o una función del front | §7 Front-end |
| La lógica de la Agenda | §7.5 |
| Los `.bat` o la forma de ejecutar el proceso | §9 Lanzadores y tareas |
| Un problema nuevo que has visto | §10 Puntos frágiles |

Si el cambio afecta a cómo se usa el proyecto (instalación, comandos, pestañas visibles), actualiza también el [README.md](../../../README.md).

Si afecta a la arquitectura (un fichero nuevo, el flujo de datos, un campo de `PL`, una pestaña, una comprobación, un skill o una regla), actualiza también [docs/ingenieria-inversa.html](../../../docs/ingenieria-inversa.html) (spec 0022): es la versión visual de este documento, escrita a mano, y la sección «Auditoría del SDD» resume el estado de cada spec. No pongas en él datos personales; ábrelo después en el navegador y comprueba que no hay errores de consola. `comprobar.py docs` (que también lanza `comprobar.py specs` al cerrar una spec) dice qué le falta: un fichero, un modo, una pestaña, un skill, una regla, una sección del plan, un hueco o una spec cerrada en el historial o la auditoría (spec 0023).

## Pasos

1. Lee la sección afectada de `ARQUITECTURA.md` (no todo el fichero).
2. Escribe el cambio en la misma redacción que el resto: español, frases cortas, tablas para listas de campos.
3. Si cambiaste un índice posicional (un array que se lee por posición), actualiza la tabla de §4.1 **y** la lectura en el código.
4. Si el documento queda desfasado en otra sección por tu cambio, corrígela también.
5. Comprueba que los nombres de funciones, ficheros y campos que citas existen de verdad (`Grep` o `Glob`). No documentes nada que no hayas visto en el código.

## Qué no documentar

- Datos personales del usuario (peso, objetivos de salud concretos, resultados de carreras con su nombre completo). Describe la lógica, no los valores.
- Credenciales ni rutas de tokens más allá de su nombre (`.garmin_tokens`).

## Al terminar

Di en una línea qué secciones has actualizado.
