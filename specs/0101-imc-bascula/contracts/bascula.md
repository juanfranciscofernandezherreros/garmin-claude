# Contrato: báscula

Sin rutas nuevas. Campo opcional `imc` (número) en:

- `PUT /api/v1/bascula/{fecha}`: si no llega, se conserva el guardado. Fuera de 10 a 80 responde 400 y no escribe, como los demás campos; un texto en lugar de un número, 422.
- `GET /api/v1/bascula`: cada medición lleva `imc` o `null`.
- Vista Peso: `campos` lo incluye si la última medición lo tiene; `columnas` e `historial`, siempre.
- Orden: `datos.py bascula AAAA-MM-DD imc=…`, con coma o punto.
