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
