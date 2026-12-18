# T005 · Presupuesto previo al piloto

**Decisión vigente.** Registro cerrado. No hay saldo real acreditado. Simulación local sin llamadas a AWS. Valores de diseño de [costes.md](../costes.md), pendientes de verificación del propietario en T058.

En la base 583e472, amplify.jsonc configura el build npm y backend vacío, sin interruptor explícito de registro. infra/template.yaml declara dos roles IAM, un grupo de logs de 14 días y una función privada de 1024 MB y 600 s. No activar más recursos.

## Simulación reproducible

Para cada dimensión, tomar el menor entre el tope de diseño y el saldo confirmado después de margen, consumo existente, otras aplicaciones y reservas pendientes. Si falta un dato, vence la evidencia o la cota superior por intento es incierta, admitir cero solicitudes. Con saldo conocido dividir por la reserva por intento y redondear hacia abajo. Aplicar el mínimo de todas las dimensiones antes de llamar y cobrar toda reserva de resultado incierto al contador interno.

| Caso sintético | Operación | Resultado |
|---|---|---|
| Función de propietario usada para piloto | 4 000 × 600 × 1 GB | 2 400 000 GB-s solo de ejecución, descartar |
| Versión limitada propuesta | 4 000 × 20 GB-s | 80 000 GB-s reservados, condicionado a validar la cota |
| Saldo ficticio de 1 199 GB-s | piso de 1 199 / 20 | 59 intentos como máximo si el resto lo permite |
| Sin saldo de transferencia acreditado | mínimo con cero | 0 aunque sobre tiempo de ejecución |
| Uso al 60 % del almacenamiento | operación con crecimiento | Cerrar altas y crecimiento, preservar derechos |

Probar al cambiar el mes UTC, con dos reservas simultáneas para el último hueco, fallo del contador y reintento. Topes iniciales de 10 cuentas, 400 intentos por cuenta y 4 000 globales al mes. Aplicar también las ventanas de correo, abuso y concurrencia de costes.md. No usar alertas como mecanismo de corte.

## Evidencias pendientes del propietario

- [ ] Plan Basic, ramas, condiciones de pausa, altas alternativas, correo y límites efectivos del proveedor.
- [ ] Factura y saldo compartido del periodo con fecha de caducidad, incluidas otras funciones, propietario, MCP e IA.
- [ ] Invocaciones, duración máxima facturable, memoria, alias, transferencias y reintentos.
- [ ] Logs, retención, compilaciones, almacenamiento de artefactos, entrega de contenido y tráfico.
- [ ] Espacio PostgreSQL, copias, índices, capacidad para borrar y exportar.
- [ ] Cierre preventivo verificado en proveedor y BFF y revisión del presupuesto agregado sin excedentes.

## T058 · Confirmación del propietario (2026-12-18)

El propietario confirma que la app de Amplify sigue en el plan **Basic** y que la factura de AWS del mes va en **0 €**.
El panel de cuentas nuevas (operaciones públicas y función pública de la Lambda), que es lo que podría facturar, sigue
cerrado; el registro queda abierto por su decisión, con el tope de cuentas de `admision_cuenta`.
