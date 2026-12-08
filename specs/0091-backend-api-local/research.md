# Investigación: Backend único con API y base de datos local

## Método

Se revisaron la constitución, las reglas de Python y lanzadores, la arquitectura vigente, la spec 0089 y sus decisiones, la API y las capas actuales de backend, el árbol SQL, los lanzadores, los módulos Python y el flujo de Notas. No se leyeron .env, tokens, datos de usuario ni la base personal. No se necesitó investigación web: las decisiones técnicas del proyecto ya existen y el propietario fijó el requisito de PostgreSQL local exclusivo. No se delegó trabajo en agentes, en cumplimiento del modo de colaboración del repositorio.

## Decisiones

### D1. Una sola base local

**Decisión**: conservar PostgreSQL como motor, pero validar estrictamente que la URL de conexión apunte a loopback. Mantener GARMIN_DB_URL como única variable. Eliminar fallback, selección de destino, certificado TLS remoto y mensajes/configuración de Supabase.

**Evidencia**: backend/app/repositories/connection.py aún lee GARMIN_DB_URL o SUPABASE_DB_URL, permite hosts remotos y prepara TLS/certificado. README, plan_bd.py, notas_local.py, los lanzadores y el esquema mantienen textos o supuestos del proveedor anterior. La spec 0088 añadió compatibilidad local, no eliminó el modo remoto.

**Razón**: el usuario confirmó que Supabase ya no existe y toda persistencia debe ir a la base local. No debe existir cambio automático de destino al fallar la base local.

**Alternativas consideradas**: dejar selección de base o modo fallback; rechazadas porque siguen ofreciendo soporte remoto. Migrar datos desde un servicio remoto; fuera de alcance y no autorizada, pues ese servicio ya no existe.

### D2. Backend como dueño de reglas y datos

**Decisión**: concentrar API, cálculos, lógica de aplicación, repositorios, integración Garmin y comandos Python de producto en backend. La interfaz web solo presenta y llama a la API. Herramientas de desarrollo, documentación, pruebas frontend y operaciones manuales protegidas Garmin permanecen fuera de backend.

**Evidencia**: backend/app ya contiene capas de API, dominio, servicios, repositorios e integración, pero existen puntos de entrada y lógica de producto Python en la raíz. La spec 0089 describe varias como fachadas transitorias.

**Razón**: cumple la petición de una ubicación clara para funcionalidad de producto y evita que haya dos ubicaciones para la autoridad del sistema.

**Alternativas consideradas**: conservar fachadas de lógica en raíz; rechazadas. Las tareas pueden mantener los comandos de uso mediante lanzadores, pero las implementaciones residirán bajo backend.

### D3. Notas por un único flujo API

**Decisión**: las rutas versionadas de Notas y Comidas pasan por router, esquema, servicio y repositorio de backend. El SQL de notas_local.py y la API HTTP manual dejan de ser una segunda implementación. La web y el programa de arranque usan FastAPI; el servidor estático solo sirve archivos del frontend.

**Evidencia**: backend/app/api/v1/notas.py, services/apuntes_service.py y repositories/notas.py ya ofrecen el flujo nuevo. notas_local.py aún tiene su propia validación, SQL y servidor http.server; la ruta compat de backend existe para clientes antiguos. En modo nuevo notas.js traduce la pantalla antigua a api.notas.

**Razón**: Notas no debe operar por libre ni tener dos dueños de persistencia. Los datos se mantienen en la tabla local garmin.notas.

**Alternativas consideradas**: mantener el endpoint antiguo con SQL duplicado o una ruta de escritura independiente; rechazadas.

### D4. API completa para acciones de producto

**Decisión**: mantener las rutas que ya cubren dashboard, vistas, plan, sync, notas y comidas; añadir API documentada para las operaciones de peso manual y báscula que hoy solo están en datos_bd.py. El dashboard seguirá recibiendo datos calculados sin consultar directamente la base.

**Evidencia**: router API actual incluye dashboard, vistas, notas, comidas, plan y sync. datos_bd.py ofrece alta/listado/borrado de pesajes y báscula solo por CLI. plan_bd.py da lectura, puesta y borrado de entradas.

**Razón**: todas las acciones ordinarias de producto deben poder consumirse desde el cliente por una API común.

**Alternativas consideradas**: SQL en frontend o conservar acciones CRUD normales como comandos separados; rechazadas. Operaciones administrativas, credenciales y acciones peligrosas que exigen confirmación permanecen como CLI backend.

### D5. Esquema local de PostgreSQL

**Decisión**: organizar el esquema y migraciones bajo backend/db, conservar tablas, índices, claves e historial necesarios, retirar dependencias de roles de base de datos que solo existían en el proveedor remoto y documentar la creación/actualización local. No recrear tablas ni borrar datos.

**Evidencia**: los SQL versionados están en db/; esquema base se llama esquema_supabase.sql e incluye referencias a roles de proveedor y RLS. La conexión local y los tests efímeros ya usan PostgreSQL.

**Razón**: el esquema es parte del backend y debe poder instalarse en PostgreSQL local sin roles o extensiones del proveedor.

**Alternativas consideradas**: dejar el SQL en raíz con nombre remoto, o conservar grants a roles externos; rechazadas. No se modificará el contenido histórico de las specs cerradas.

### D6. Separación de procesos y salidas offline

**Decisión**: mantener API local en 5182 y frontend estático en 5180, coordinados por el lanzador local. El backend calcula snapshots para Cordova, Android y Connect IQ desde PostgreSQL local; las apps siguen consultando snapshots sin conexión.

**Evidencia**: la spec 0089 ya definió los puertos, snapshots y separación de imports; backend/app/services contiene servicios de snapshots.

**Razón**: conserva producto y operación actual con una frontera limpia: solo servidor API accede a datos, clientes presentan snapshots o respuestas.

**Alternativas consideradas**: permitir acceso directo de frontend/apps a PostgreSQL o incluir calculadores duplicados; rechazadas.

### D7. Credenciales y tareas manuales

**Decisión**: inicio de sesión Garmin, backfill, tareas de mantenimiento y acciones que podrían escribir en Garmin permanecen en comandos backend con sus protecciones. La API local no acepta comandos, tokens, SQL arbitrario ni parámetros de borrado masivo.

**Evidencia**: la constitución protege escrituras hacia Garmin y la API v1 ya limita las opciones de sincronización.

**Razón**: mantener el requisito de confirmación, minimizar la superficie de ataque y no convertir las peticiones HTTP en una vía de ejecución de comandos.

**Alternativas consideradas**: exponer credenciales o control de comandos en API; rechazadas.

### D8. Constitución e historial

**Decisión**: actualizar el principio de persistencia de la constitución para hacer local-only, con el incremento de versión que exige su gobierno. Actualizar reglas y documentación activas. Conservar specs cerradas, changelog e informes históricos sin reescribirlos.

**Evidencia**: constitución actual y documentos vigentes aún describen Supabase como destino posible, mientras los principios de Git prohíben alterar la historia cerrada.

**Razón**: producto, normas y documentación activa deben coincidir, preservando la auditoría histórica.

**Alternativas consideradas**: cambiar código pero dejar la constitución con dos destinos; rechazado por principio II y gobierno. Reescribir specs históricas; rechazado por política de conservación.

## Inventario Python observado

### Implementación o entrada de producto que debe quedar bajo backend

- backfill_stats.py: recuperación histórica y llamadas Garmin.
- build_dashboard.py: mezcla lectura/cálculo/snapshots y ensamblado HTML; hay que separar el trabajo de backend del builder de frontend.
- coach.py y datos_dashboard.py: compatibilidad y composición legacy de cálculos, deben integrarse o retirarse tras equivalencia.
- datos_bd.py y plan_bd.py: CLI sobre repositorios backend; trasladar implementación de comandos.
- garmin_details.py, garmin_login.py y garmin_sync.py: comandos que usan la integración Garmin.
- notas_local.py: servidor legacy, SQL propio y launcher de API/frontend; retirar la lógica de negocio duplicada.
- dashboard_al_dia.py: orquestación cotidiana del producto; trasladar su lógica CLI.
- backend/app y backend/tests: permanecen como backend.

### No pertenece al backend de producto

- comprobar.py y pruebas de proceso bajo specs: validan el repositorio y deben seguir fuera.
- docs/generar.py: publica artefactos documentales.
- frontend/ensamblar.py, frontend/tests y serve.py: ensamblado y servicio estático de presentación.
- scripts/entrenamientos y scripts/material: acciones manuales protegidas para Garmin, según la regla existente.
- Pruebas y utilidades específicas dentro de frontend, docs y specs permanecen junto a sus áreas.

El árbol detallado de ficheros, imports y lanzadores se convierte en tareas de traslado y de corrección de referencias. Esta investigación no edita producción ni archivos de datos.
