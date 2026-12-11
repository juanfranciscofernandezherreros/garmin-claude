# Diseño de contrato candidato

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

Inventariar rutas reales en docs/openapi-v1.json y clientes, matriz campo→consumidor→propósito→origen→versión→invalidación. Definir proyección común/por vista, detalle por identificador, status y ETag según contrato aprobado, errores sanitizados y usuario_actual(). Versionar si se rompe compatibilidad; mantener cliente generado. Medir bytes brutos/transferidos con mismo método y cargas por pestaña. Comparar dashboard/vistas antes de eliminar duplicidad.

No se aprueban rutas ni se cambia OpenAPI desde este borrador. Confirmar contrato definitivo en la rama real.
