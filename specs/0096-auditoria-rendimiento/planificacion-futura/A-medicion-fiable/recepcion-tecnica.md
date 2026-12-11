# Recepción técnica A — revisión estática

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

servidor_fixtures.py importa comprobar y usa _buscar_navegador al emitir JSON de listo; navegador.cjs espera ese JSON, comprueba tres puertos y crea perfil temporal; benchmark.cjs usa cinco muestras y CPU ×4, compila con execSync. montaje.py admite asegurar(guion, raiz=...) y construir_dist(..., compilado=...), pero por defecto escribe dist-react y reemplaza destino. Harness arranque elimina dist-react/.huella para frío. medidas.Ejecucion registra SHA corto y merge-base; comparar comprueba entorno/configuración/condiciones pero no reconstruye dirty.

| Unidad | Archivo y entrega técnica esperada |
|---|---|
| P10-A/B | Localizar detector actual de navegador y reutilizar en servidor fixture; emitir JSON de listo solo con resultado válido; error acotado, sin datos privados. Evitar dependencia inversa a comprobar.py si es viable. |
| P10-C/D | Revisar timeout y cierre de proceso/CDP, selectores históricos y CPU ×4; conservar CLI --json/--build si compatible. Aislar también orden build del benchmark histórico; su temporal actual no garantiza aislamiento. Documentar no comparabilidad si cambia método. |
| P27-A/B | medidas.py: SHA completo, estado árbol permitido, SHA-256 de archivos rastreados permitidos y fixtures. Modo reproducible exige estado limpio de fuentes relevantes y falla antes de medir si no identifica versión; distinguir modo diagnóstico. |
| P27-C/D | test_medidas.py: limpio/dirty, cambio huella, Git no disponible, paths privados rechazados, schema version y comparación. No publicar dirty como reproducible; preservar lector formato 1 o documentar versión. |
| P28-A/B | arranque.py y montaje.py: compilación propia y argumento compilado si viable, sin unlink de dist-react/.huella real. Dependencias fuera del cronómetro, no instalar durante medición aislada; si no se puede demostrar, revisar alcance. |
| P28-C/D | test_arranque.py y guardas: árbol build previo intacto byte a byte, fallo compilación, puertos ocupados, temporales propios retirados. Nuevo arranque sintético y repetición seleccionada. |

Orden: diagnóstico estático P10/P28 y decisión aislamiento; escribir código/tests de las tres historias; ejecutar comprobaciones de aislamiento imprescindibles antes de cualquier build; suite agrupada al final y medición nueva seleccionada. No repetir CI histórica. No cambiar producto fuera de autorización.
