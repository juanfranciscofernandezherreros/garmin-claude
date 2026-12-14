# Modelo de datos

## CopiaSesionGarmin

Representa la última versión local conocida de una sesión externa: `id`, `user_id`, `garmin_id` si existe, `fecha`, contenido deportivo disponible, estado de detalle y `consultada_en`. El identificador externo no se inventa y todo queda aislado por usuario.

## DiferenciaPlanGarmin

Relaciona una sesión local y una copia Garmin. Contiene `id`, `user_id`, referencias opcionales a ambos lados, `tipo` (coincidente, solo local, solo Garmin, modificada, cancelada, posible duplicado o conflicto), decisión, huellas resumidas y fecha de comparación.

## OperacionPlanGarmin

Registra la aplicación: `id`, `user_id`, diferencia, dirección, estado, confirmación, intento y resultado resumido. Estados: `pendiente`, `confirmada`, `en_curso`, `aplicada`, `rechazada`, `error`, `incierta` y `resuelta`.

## EstadoDescargaPlan

Una fila por usuario e intervalo normalizado, con la última descarga válida, su fecha y su resultado.

## Reglas de decisión

- Una sesión con identidad Garmin se considera la misma entidad aunque cambie su contenido.
- Sin identidad, solo se propone equivalencia si fecha y contenido estructurado son inequívocos; si no, queda como posible duplicado.
- Una sesión desaparecida en un lado no se borra automáticamente: queda como `cancelada` o pendiente de decisión.
- La previsión base y las sesiones importadas permanecen separadas hasta una vinculación explícita.

## Transiciones

`pendiente -> confirmada -> en_curso -> aplicada` solo tras selección, confirmación y resultado seguro. Un rechazo confirmado puede volver a `pendiente`; `incierta` no vuelve a `en_curso` sin consulta o resolución explícita.
