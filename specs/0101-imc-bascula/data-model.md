# Modelo de datos: IMC en la báscula

## `garmin.bascula` (cambia)

| Columna | Tipo | Reglas |
|---|---|---|
| `imc` | `NUMERIC(4, 1)`, admite nulo | `BETWEEN 10 AND 80` |

- El resto de la tabla, su clave `(user_id, fecha)` y su RLS no cambian.
- Las filas existentes quedan con `imc` nulo; no se rellena nada.
- Migración `0101_imc_bascula.sql`: `ADD COLUMN IF NOT EXISTS`, repetible y sin borrar datos.
- `schema.sql`: la columna en el `CREATE TABLE` y el mismo `ALTER TABLE` para instalaciones anteriores.

## En el código

- `BASCULA["imc"] = (10, 80, 1)`, detrás de `peso`: valida, redondea y da el orden de lectura.
- `CAMPOS`: `("imc", "IMC", "", 1, "menos")`, detrás de `peso`.
