# Inventario estático de 0106 · base 583e472

Las 35 parejas método/ruta coinciden con la [matriz de permisos y efectos](../contracts/matriz-operaciones.md). Los permisos de la matriz son los propuestos. Falta su verificación en ejecución.

El BFF app/api/v1/[...path]/route.js valida la sesión con el proveedor y restringe por id=1 y username. No retirar esa condición sin el vínculo y las políticas de T008–T018. El login no figura en FastAPI. app/mcp/route.js y app/_lib/mcp.mjs requieren ámbito de propietario y lista de lecturas. El evento privado de Lambda deberá transportar identidad de servidor. La identidad ambiental de connection.py solo es válida localmente.

POST /recalculo llama a aplicar y puede escribir en Garmin. RUTAS_SOLO_PC limita plan-garmin, sin cubrir ese efecto. Revisar T038 antes de cambiarlo. Separar sync, publicación de PDF e IA. La caché de dashboard_cache.py, las conexiones reutilizadas y los 304 de etagCache.ts por URL requieren aislamiento e invalidación al cambiar sesión. La migración revoca permisos de PUBLIC sobre esquema y funciones. Verificar los privilegios efectivos del proveedor en T057.

## Referencias de revisión

Líneas con SQL, ejecución, permisos, disparadores o cachés. Incluye declaraciones parciales y consultas dinámicas por punto de ejecución. La copia y sincronización CLI deben conservar ámbito explícito. Revisar claves globales de actividades, historial de plan al borrar, detalle compacto y permisos de funciones.

- `backend/app/repositories/comidas.py` · 14, 15, 21, 25, 30, 35
- `backend/app/repositories/connection.py` · 204, 236, 247, 248, 249, 293, 309, 351, 357, 359
- `backend/app/repositories/entrenamientos_pdf.py` · 34, 43, 45, 49, 59, 61, 62, 66, 67, 75, 77, 87, 88, 120, 123, 126, 133, 138, 139, 147, 151, 160, 161, 170, 182, 183, 185, 190, 192, 208, 209, 211, 213, 214, 216, 228, 241, 242, 283, 284
- `backend/app/repositories/garmin_data.py` · 35, 55, 59, 66, 72, 76, 77, 82, 83, 85, 99, 105, 108, 109, 118, 121, 124, 125, 127, 129, 133, 134, 138, 142, 148, 150, 152, 155, 156, 158, 160, 164, 168, 171, 177, 180, 184, 188, 189, 194, 195, 240, 245, 246, 247, 249, 250, 258, 264, 278, 322, 323, 349, 357, 369, 381, 389, 390, 412, 413, 416, 419, 422, 424, 425
- `backend/app/repositories/huella.py` · 10, 12, 13, 17, 18
- `backend/app/repositories/notas.py` · 14, 15, 21, 25, 30, 35
- `backend/app/repositories/peso.py` · 8
- `backend/app/repositories/plan_codigo.py` · sin coincidencia directa
- `backend/app/repositories/plan_garmin.py` · 20, 21, 24, 27, 39, 40, 41, 61, 69, 78, 79, 82
- `backend/app/repositories/seguimiento.py` · 10, 11, 17, 21, 22, 27
- `backend/app/repositories/training_plan.py` · 13, 20, 35, 36, 39, 82, 83, 84, 85, 91, 94, 97, 98, 101, 108
- `backend/app/repositories/user_context.py` · 1, 7
- `backend/app/cli/backfill_stats.py` · 11
- `backend/app/cli/copia.py` · 18, 50, 67, 102, 111
- `backend/app/cli/dashboard_al_dia.py` · sin coincidencia directa
- `backend/app/cli/datos.py` · 14, 22, 58
- `backend/app/cli/garmin_details.py` · 8
- `backend/app/cli/garmin_login.py` · 7
- `backend/app/cli/garmin_sync.py` · 12
- `backend/app/cli/plan.py` · 18
- `backend/app/cli/servidor_local.py` · 19, 40, 72, 74, 77
- `backend/app/services/apuntes_service.py` · sin coincidencia directa
- `backend/app/services/bascula_service.py` · sin coincidencia directa
- `backend/app/services/dashboard_cache.py` · 51, 75
- `backend/app/services/dashboard_service.py` · sin coincidencia directa
- `backend/app/services/importador_pdf_entrenamientos.py` · sin coincidencia directa
- `backend/app/services/notacion_entrenamientos.py` · sin coincidencia directa
- `backend/app/services/peso_service.py` · sin coincidencia directa
- `backend/app/services/plan_service.py` · sin coincidencia directa
- `backend/app/services/proyeccion_vistas.py` · sin coincidencia directa
- `backend/app/services/publicacion_entrenamiento.py` · 69, 176
- `backend/app/services/recalculo_service.py` · 61, 62
- `backend/app/services/sincronizacion_plan.py` · sin coincidencia directa
- `backend/app/services/sync_launcher.py` · sin coincidencia directa
- `backend/app/services/sync_nube.py` · 47
- `backend/app/services/sync_service.py` · sin coincidencia directa
- `backend/app/services/vistas_service.py` · sin coincidencia directa
- `backend/app/api/v1/bascula.py` · 21
- `backend/app/api/v1/comidas.py` · 28
- `backend/app/api/v1/dashboard.py` · 20, 22, 24, 33, 35, 37
- `backend/app/api/v1/entrenamientos_pdf.py` · sin coincidencia directa
- `backend/app/api/v1/notas.py` · 28
- `backend/app/api/v1/peso.py` · 20
- `backend/app/api/v1/plan.py` · 31
- `backend/app/api/v1/plan_garmin.py` · 15
- `backend/app/api/v1/recalculo.py` · 17
- `backend/app/api/v1/seguimiento.py` · 21
- `backend/app/api/v1/sync.py` · 14
- `backend/app/api/v1/vistas.py` · 18, 20, 28, 32, 40
- `backend/db/migrations/0057_deshacer.sql` · 4, 5, 11, 13, 14, 20, 21, 22, 23, 26, 27, 28, 29, 30, 31, 32, 33, 35
- `backend/db/migrations/0057_usuarios.sql` · 3, 6, 8, 11, 13, 15, 16, 17, 21, 22, 23, 24, 30, 32, 34, 35, 40, 41, 42, 43, 44, 45, 46, 47, 49, 51, 52, 58, 59, 60, 61
- `backend/db/migrations/0060_bascula.sql` · 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 20
- `backend/db/migrations/0064_comidas.sql` · 3, 4, 7, 8, 12, 13
- `backend/db/migrations/0099_plan_sesiones.sql` · 3, 5, 7, 12, 14, 22, 24, 26, 28, 29, 30, 32, 36, 38, 46, 48
- `backend/db/migrations/0100_un_solo_boton.sql` · 3, 4, 5, 6, 7
- `backend/db/migrations/0101_imc_bascula.sql` · 2
- `backend/db/migrations/0102_seguimiento.sql` · 2, 3, 9
- `migrations/20261215170000_garmin.sql` · 3, 7, 8, 10, 12, 15, 17, 19, 20, 21, 24, 27, 28, 33, 34, 35, 37, 38, 43, 44, 45, 50, 51, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 69, 71, 72, 77, 78, 81, 84, 85, 87, 90, 91, 94, 95, 98, 99, 103, 106, 107, 117, 119, 122, 124, 126, 128, 131, 132, 134, 135, 136, 137, 138, 143, 145, 147, 149, 151, 160, 164, 165, 171, 172, 176, 178, 180, 181, 187, 194, 198, 200, 205, 207, 215, 217, 219, 221, 222, 223, 226, 228, 230, 235, 236, 237, 239, 240, 247, 249, 255, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 279, 280, 281
- `app/_lib/mcp.mjs` · sin coincidencia directa
- `app/_lib/panel.mjs` · sin coincidencia directa
- `backend/db/schema.sql` · 4, 8, 9, 11, 13, 16, 18, 20, 21, 22, 25, 28, 29, 34, 35, 36, 38, 39, 44, 45, 46, 51, 52, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 70, 72, 73, 78, 79, 82, 85, 86, 88, 91, 92, 95, 96, 99, 100, 104, 107, 108, 118, 120, 123, 125, 127, 129, 132, 133, 135, 136, 137, 138, 139, 144, 146, 148, 150, 152, 161, 165, 166, 172, 173, 177, 179, 181, 182, 188, 189, 196, 200, 202, 207, 209, 217, 219, 221, 223, 224, 225, 228, 230, 232, 237, 238, 239, 241, 242, 249, 251, 257, 258, 262, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278, 279, 280, 281, 283, 284, 285
- `backend/app/lambda_handler.py` · 27, 42, 134
- `app/api/v1/[...path]/route.js` · 20, 27, 67, 97, 121, 126, 140
- `app/mcp/route.js` · 12, 14, 70, 74
- `frontend/src/api/etagCache.ts` · 1, 2, 6, 10, 12, 15, 22, 29, 30, 31, 32
- `frontend/src/api/client.ts` · 4, 16, 18
