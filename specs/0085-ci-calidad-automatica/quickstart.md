# Guía rápida de validación — Spec 0085

## Local

Desde la raíz y con la rama del cambio:

```powershell
.\.venv\Scripts\python.exe comprobar.py ci
```

El resultado debe mostrar cada comprobación como `OK`, `ERROR` u `OMITIDA`, y salir con código distinto de cero si falla o se omite una prueba obligatoria.

## CI

1. Abrir o actualizar una Pull Request contra `main`.
2. Comprobar el workflow `CI / calidad obligatoria`.
3. Revisar `$GITHUB_STEP_SUMMARY` para ver la tabla de resultados.
4. Usar `workflow_dispatch` para una ejecución manual.

## Pruebas negativas

- Provocar un fallo sintético: el comando local y el workflow deben fallar.
- Marcar temporalmente una prueba obligatoria como no ejecutable: debe aparecer como `OMITIDA` y fallar el resultado global.
- Ejecutar la prueba Git en un repositorio temporal: el repositorio original y `main` deben permanecer sin cambios.

## Seguridad

Confirmar que no se solicitan credenciales, no se conecta con Garmin/Supabase y el workflow declara solo permisos de lectura.

## Cierre

Ejecutar `comprobar.py specs`, `docs` y `git`. El ruleset de `main` no se modifica en esta spec.
