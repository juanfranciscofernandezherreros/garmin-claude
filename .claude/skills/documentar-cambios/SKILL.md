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

Si afecta a la arquitectura (un fichero nuevo, el flujo de datos, un campo de `PL`, una pestaña, una comprobación, un skill o una regla), actualiza también la ingeniería inversa (specs 0022–0024). **No edites `docs/ingenieria-inversa.html`**: lo escribe `docs/generar.py`. Cambia sus fuentes:
- el texto o un diagrama: `docs/fuente/cuerpo.html` y `docs/fuente/diagramas.svg`;
- un fichero nuevo: `docs/fuente/ficheros.json` (si falta, el generador lo dice);
- una regla o una pestaña nueva: `docs/fuente/reglas.json` o `docs/fuente/pestanas.json`.

Después ejecuta `python docs/generar.py`. Lo que sale del código (modos, skills, secciones del plan, auditoría) se actualiza solo. `comprobar.py docs` falla si el HTML no está regenerado. No pongas datos personales en las fuentes.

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
