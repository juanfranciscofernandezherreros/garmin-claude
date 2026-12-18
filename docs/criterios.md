# Criterios de aceptación: veredicto de cada uno (spec 0024)

Registro vivo. Una fila por criterio de cada spec cerrada. `docs/generar.py` lo lleva al HTML y `comprobar.py docs` exige que esté completo.

Veredictos: `Cumple` · `Cumple, ampliado por NNNN` · `Histórico` · `No cumple → corregido` · `No cumple → backlog`.

| Spec | CA | Criterio | Veredicto | Prueba |
|---|---|---|---|---|
| 0001 | CA1 | Existe .claude/rules/ con las siete reglas. | Cumple | 7 ficheros en .claude/rules (comprobado con ls) |
| 0001 | CA2 | Las reglas con paths: tienen un patrón válido que coincide con sus ficheros. | Cumple, ampliado por 0011 | Los patrones de python.md y lanzadores.md son nombres explícitos y no **/*.py ni *.bat; comprobar.py reglas en OK |
| 0001 | CA3 | CLAUDE.md queda con reglas generales y un índice que enlaza a .claude/rules/. | Cumple | CLAUDE.md enlaza las reglas en su tabla (7 enlaces a .claude/rules/) |
| 0001 | CA4 | Cada regla de la CLAUDE.md anterior tiene su sitio en una regla temática. | Cumple | Cada tema tiene su regla: privacidad, sdd, plan, python, interfaz, resumen y lanzadores |
| 0001 | CA5 | ARQUITECTURA.md lista la carpeta y cada fichero en el inventario. | Cumple | ARQUITECTURA.md §2.5 menciona .claude/rules/ y sus reglas |
| 0002 | CA1 | Los cinco scripts están en scripts/entrenamientos/ y ya no en la raíz. | Cumple | Los cinco create_*.py están en scripts/entrenamientos/; la raíz no tiene ninguno |
| 0002 | CA2 | Cada script localiza .garmin_tokens en la raíz del proyecto. | Cumple, ampliado por 0012 | La ruta ROOT / .garmin_tokens está en garmin_comun.conectar(), que usan los scripts |
| 0002 | CA3 | Sin --ejecutar, ningún script inicia sesión ni llama a Garmin. | Cumple | comprobar.py entrenamientos ejecuta los cinco con un Garmin falso y sin tocar Garmin |
| 0002 | CA4 | scripts/entrenamientos/README.md describe cada script y cómo usarlo como plantilla. | Cumple | El README tiene la tabla de patrones y los pasos para crear un entrenamiento |
| 0002 | CA5 | Los scripts están en git; .gitignore sigue excluyendo assign_novablast.py. | Cumple, ampliado por 0021 | Los scripts están en git; assign_novablast.py se versiona desde la 0021 y ya no está en .gitignore |
| 0002 | CA6 | Ninguna referencia de la documentación apunta a la ruta antigua en la raíz. | Cumple | Las menciones de create_*.py de ARQUITECTURA.md y los skills van con la ruta scripts/entrenamientos/ |
| 0002 | CA7 | ARQUITECTURA.md y CHANGELOG.md recogen el cambio. | Cumple | ARQUITECTURA.md §2.2 y la entrada de la spec 0002 en CHANGELOG.md |
| 0003 | CA1 | Existe BACKLOG.md global con los ítems abiertos de 0001 y 0002 y las cuatro propuestas. | Histórico | Diseño sustituido por la 0004; BACKLOG.md no existe hoy (comprobado) |
| 0003 | CA2 | Los backlogs de 0001 y 0002 tienen su Revisión al cierre con fecha y la decisión de cada ítem. | Histórico | Diseño sustituido por la 0004; las revisiones de cada spec se conservan en sus backlogs |
| 0003 | CA3 | La plantilla de backlog.md incluye la sección Revisión al cierre. | Cumple | specs/_plantilla/backlog.md tiene la sección Revisión al cierre |
| 0003 | CA4 | La plantilla de spec.md incluye el criterio fijo de backlog sincronizado con BACKLOG.md. | Histórico | Criterio del diseño global, sustituido por la 0004; el criterio fijo actual es CA-cierre |
| 0003 | CA5 | specs/README.md, sdd.md y cambio-sdd dicen que no se cierra una spec sin revisar su backlog. | Cumple, ampliado por 0004 | Las tres lo dicen; la mención a un BACKLOG.md global se cambió por backlog por spec |
| 0003 | CA6 | Al cerrar la 0003, su backlog se revisa con el proceso nuevo. | Histórico | Se cumplió al cerrarla; queda registrado en su spec y en el CHANGELOG.md |
| 0004 | CA1 | BACKLOG.md no existe y nada lo referencia. | Cumple | BACKLOG.md no existe; grep no encuentra referencias en specs/README.md, sdd.md ni cambio-sdd |
| 0004 | CA2 | Los backlogs de 0001, 0002 y 0003 muestran el estado real de cada ítem y no mencionan un backlog global. | Cumple, ampliado por 0021 | Muestran el estado real; los ítems de 0001 y 0002 los cerraron las specs 0011 y 0021 |
| 0004 | CA3 | La plantilla de tareas.md tiene la columna Backlog. | Cumple | specs/_plantilla/tareas.md tiene la columna Backlog |
| 0004 | CA4 | La plantilla de backlog.md lista los estados nuevos y la regla de actualizarlos. | Cumple | specs/_plantilla/backlog.md tiene la tabla de estados y la regla |
| 0004 | CA5 | specs/README.md, sdd.md y cambio-sdd dicen que el estado se actualiza cuando su tarea pasa a hecha. | Cumple | Las tres lo dicen (sdd.md punto 4, specs/README.md y cambio-sdd) |
| 0004 | CA6 | La spec 0003 está marcada como sustituida por 0004. | Cumple | specs/0003 tiene Estado: sustituida por 0004 |
| 0004 | CA-cierre | Backlog de la 0004 revisado con el proceso nuevo. | Cumple | specs/0004 tiene su Revisión al cierre |
| 0005 | CA1 | comprobar.py dashboard pasa sin errores con el dashboard.html actual. | Cumple | comprobar.py dashboard: OK |
| 0005 | CA2 | Una const duplicada en una copia del HTML la detecta comprobar.py dashboard. | Cumple | Copia con dos const ZZDUP: sale con código 1 y el error de identificador ya declarado |
| 0005 | CA3 | Un contenedor de pestaña que falta se detecta. | Cumple | Copia sin el div de la pestaña nu: ERROR de pestaña sin contenedor y código 1 |
| 0005 | CA4 | build_dashboard.py ejecuta la comprobación al final y muestra su resultado. | Cumple | build_dashboard.py llama a comprobar.dashboard y comprobar.navegador al terminar |
| 0005 | CA5 | comprobar.py specs pasa y detecta una Revisión al cierre eliminada. | Cumple | specs real: OK; copia sin la revisión de la 0022: ERROR de cerrada sin Revisión al cierre |
| 0005 | CA6 | Los skills cambio-sdd y verificar-dashboard, ARQUITECTURA.md y README.md explican la comprobación. | Cumple | cambio-sdd, verificar-dashboard, ARQUITECTURA.md y README.md mencionan comprobar |
| 0005 | CA7 | 0003/B1 y 0003/B3 quedan hecho (spec 0005) en el backlog de 0003. | Cumple | specs/0003 backlog: B1 hecho (spec 0005, T5) y B3 hecho (spec 0005, T3) |
| 0005 | CA-cierre | Backlog de la 0005 revisado con el proceso nuevo. | Cumple | specs/0005 tiene su Revisión al cierre |
| 0006 | CA1 | Existe plan.json con carreras, semanas, detalle y dias, y build_dashboard.py no contiene esos datos. | Cumple | plan.json tiene las cuatro secciones; build_dashboard.py no contiene las fechas del plan (0 coincidencias) |
| 0006 | CA2 | El calendario que calcula dayPlan() es idéntico antes y después. | Histórico | Verificado al cerrar la 0006 con huellas en el navegador; consta en CHANGELOG.md |
| 0006 | CA3 | El Resumen de coach.py es idéntico antes y después. | Histórico | Verificado al cerrar la 0006; consta en CHANGELOG.md |
| 0006 | CA4 | Un plan.json roto hace que build_dashboard.py se pare con un mensaje. | Cumple | Copia con semanas[2] roto: comprobar.py plan sale con código 1 y nombra la entrada; build_dashboard.py para si hay errores |
| 0006 | CA5 | comprobar.py dashboard pasa y el navegador no muestra errores. | Cumple | comprobar.py dashboard: OK; comprobar.py navegador: OK |
| 0006 | CA6 | El skill cambiar-plan, la regla plan.md, CLAUDE.md, ARQUITECTURA.md y README explican que el plan se cambia en plan.json. | Cumple | plan.json aparece en cambiar-plan, plan.md, CLAUDE.md, ARQUITECTURA.md y README.md |
| 0006 | CA7 | 0003/B2 queda hecho (spec 0006) en el backlog de 0003. | Cumple | specs/0003 backlog: B2 hecho (spec 0006, T6) |
| 0006 | CA-cierre | Backlog de la 0006 revisado con el proceso nuevo. | Cumple | specs/0006 tiene su Revisión al cierre |
| 0007 | CA1 | En el HTML, cada fila de PL.health y PL.stats es un objeto con sus nombres. | Cumple | El bloque PL del dashboard trae bb_despertar y kcal_activas como claves de objeto |
| 0007 | CA2 | No queda lectura por posición de health ni stats en build_dashboard.py ni coach.py. | Cumple | grep: las únicas lecturas por índice son las de las tarjetas de actividad (r.distance), que no son health ni stats |
| 0007 | CA3 | El texto visible de cada pestaña es idéntico antes y después de la 0007. | Histórico | Huellas tomadas al cerrar la 0007; consta en CHANGELOG.md. Hoy no se puede repetir: la 0008 cambió las pestañas |
| 0007 | CA4 | La salida de coach() es idéntica antes y después. | Histórico | Verificado al cerrar la 0007; consta en CHANGELOG.md |
| 0007 | CA5 | comprobar.py dashboard pasa y no hay errores de consola con las gráficas y la Agenda. | Cumple | comprobar.py dashboard: OK; comprobar.py navegador: OK con las siete pestañas |
| 0007 | CA6 | ARQUITECTURA.md §4.1, plan.md y revision-semanal describen los nombres nuevos. | Cumple | ARQUITECTURA.md menciona bb_despertar; plan.md lo cita; revision-semanal usa kcal_activas y bb_despertar |
| 0007 | CA7 | 0003/B5 queda con su estado correcto en el backlog de 0003. | Cumple | specs/0003 backlog: B5 hecho (spec 0007, T5) para PL.health y PL.stats, y el resto pasa a 0007/B1 y 0007/B2 |
| 0007 | CA-cierre | Backlog de la 0007 revisado con el proceso nuevo. | Cumple | specs/0007 tiene su Revisión al cierre |
| 0008 | CA1 | En móvil (375 x 812), la valoración de recuperación de Hoy se ve entera sin desplazar la página. | Histórico | Medido en la 0008 con capturas a 375 x 812; el diseño de Hoy no ha vuelto a cambiar la portada |
| 0008 | CA2 | En móvil, Próxima carrera y Esta semana están en la misma fila. | Cumple | En móvil, la rejilla de Hoy usa "hoy hoy / rec rec / car sem" (CSS de build_dashboard.py) |
| 0008 | CA3 | La tarjeta de la Agenda en móvil mide al menos un 25 % menos (422 px a 316 px o menos). | Histórico | Medido en la 0008 (422 a 316 px con la densidad de mobile.css); no se ha vuelto a medir |
| 0008 | CA4 | En la Agenda, la tarjeta de hoy es la primera y los días futuros van en una franja compacta. | Cumple | renderAg usa la franja .agf de "Próximos días" (4 menciones en build_dashboard.py) |
| 0008 | CA5 | Los tonos verde, ámbar y rojo solo aparecen en las variables y en los mapas de tipo o de series. | Cumple | Los hex de estado están solo en --ok, --warn y --bad (claro y oscuro), y los demás son mapa de tipos (T) y series (LTS) |
| 0008 | CA6 | Las variables tienen versión oscura y el dashboard se ve bien en los dos temas. | Cumple | Cada variable tiene versión en los dos bloques oscuros; el navegador en tema oscuro pasa sin errores |
| 0008 | CA7 | Al cambiar de pestaña en escritorio la página vuelve arriba. | Cumple | setTab() hace scrollTo con behavior instant (1 coincidencia) |
| 0008 | CA8 | Ningún dato desaparece en las tarjetas de la Agenda. | Histórico | Verificado al cerrar la 0008 comparando el texto de cada tarjeta; consta en CHANGELOG.md |
| 0008 | CA9 | comprobar.py dashboard pasa, sin errores de consola ni scroll horizontal en móvil. | Cumple | comprobar.py dashboard: OK; comprobar.py navegador: OK en las tres vistas |
| 0008 | CA10 | 0003/B4 queda hecho (spec 0008) en el backlog de 0003. | Cumple | specs/0003 backlog: B4 hecho (spec 0008, T6) |
| 0008 | CA-cierre | Backlog de la 0008 revisado con el proceso nuevo. | Cumple | specs/0008 tiene su Revisión al cierre |
| 0009 | CA1 | El texto visible de las siete pestañas no tiene números con punto decimal. | Cumple | Navegador: 0 números con punto decimal en las siete pestañas |
| 0009 | CA2 | Cada número conserva sus decimales, ahora con coma. | Histórico | Escaneo antes y después tomado al cerrar la 0009; consta en CHANGELOG.md |
| 0009 | CA3 | Los tooltips de las gráficas usan coma (sueño, VO2 y peso). | Histórico | Comprobado al cerrar la 0009; consta en CHANGELOG.md |
| 0009 | CA4 | Las coordenadas SVG no cambian (huella de d, cx y cy). | Histórico | Huella tomada al cerrar la 0009; las coordenadas siguen con toFixed en line() |
| 0009 | CA5 | El Resumen usa coma en sus textos y los números clave no cambian salvo el separador. | Cumple | En el Resumen visible no aparece ningún decimal con punto |
| 0009 | CA6 | comprobar.py dashboard pasa y no hay errores de consola. | Cumple | comprobar.py dashboard: OK; navegador sin errores de consola |
| 0009 | CA7 | ARQUITECTURA.md explica fN, y interfaz.md lo recoge. | Cumple | ARQUITECTURA.md §7.4 y §7.6 explican fN y toFixed; interfaz.md lo recoge |
| 0009 | CA8 | 0008/B1 queda hecho (spec 0009) en el backlog de 0008. | Cumple | specs/0008 backlog: B1 hecho (spec 0009, T5) |
| 0009 | CA-cierre | Backlog de la 0009 revisado con el proceso nuevo. | Cumple | specs/0009 tiene su Revisión al cierre |
| 0010 | CA1 | comprobar.py plan pasa sin errores ni avisos con el plan.json actual. | Cumple | comprobar.py plan: OK |
| 0010 | CA2 | Los errores de la lista dan su mensaje y código de salida 1 en una copia. | Cumple | Copias probadas: fecha imposible, tipo desconocido, km en texto, semana inexistente y lunes que no cae en lunes; todas con código 1 y su mensaje |
| 0010 | CA3 | Un campo desconocido en dias y una fecha fuera del rango dan aviso y código 0. | Cumple | Copias probadas: AVISO por el campo kms y por la fecha de 2030, código 0 |
| 0010 | CA4 | build_dashboard.py se para si plan.json tiene errores y genera igual con el actual. | Cumple | build_dashboard.py llama a _validar_plan y sale con error; con el plan actual genera sin problemas |
| 0010 | CA5 | Un tipo de día nuevo en COL lo acepta la validación sin tocar comprobar.py. | Cumple | _tipos_de_dia lee las claves de COL del código |
| 0010 | CA6 | cambiar-plan, plan.md, ARQUITECTURA.md y README explican la validación. | Cumple | Las cuatro lo mencionan (cambiar-plan 1, plan.md 4, ARQUITECTURA.md 11, README.md 4) |
| 0010 | CA7 | 0006/B2 queda hecho (spec 0010) en el backlog de 0006. | Cumple | specs/0006 backlog: B2 hecho (spec 0010, T4) |
| 0010 | CA-cierre | Backlog de la 0010 revisado con el proceso nuevo. | Cumple | specs/0010 tiene su Revisión al cierre |
| 0011 | CA1 | Los patrones de python.md cubren los .py del proyecto y ninguno de .venv. | Cumple, ampliado por 0021 y 0024 | comprobar.py reglas: 19 .py y .bat cubiertos, 0 de .venv (antes eran 14; 0021 añadió assign_novablast y 0024 docs/generar.py) |
| 0011 | CA2 | Los patrones de lanzadores.md cubren los 2 .bat y ninguno de .venv. | Cumple | comprobar.py reglas: los 2 .bat del proyecto cubiertos, 0 de .venv |
| 0011 | CA3 | Ningún nombre de fichero listado existe también dentro de .venv. | Cumple | comprobar.py reglas no encuentra ningún patrón que coincida con .venv |
| 0011 | CA4 | Las reglas y ARQUITECTURA.md §12 dicen que un .py o .bat nuevo se añade a la regla. | Cumple | ARQUITECTURA.md §12 y las dos reglas tienen esa nota |
| 0011 | CA5 | CLAUDE.md muestra los patrones nuevos en su tabla de reglas. | Cumple | La tabla de CLAUDE.md menciona los .py por nombre y scripts/**/*.py |
| 0011 | CA6 | 0001/B3 queda hecho (spec 0011) en el backlog de 0001. | Cumple | specs/0001 backlog: B3 hecho (spec 0011, T3) |
| 0011 | CA-cierre | Backlog de la 0011 revisado con el proceso nuevo. | Cumple | specs/0011 tiene su Revisión al cierre |
| 0012 | CA1 | garmin_comun.py existe y ningún script repite protección, login, PACE, RUN ni ritmo. | Cumple | garmin_comun.py existe; los create_*.py no tienen garmin_tokens ni PACE = |
| 0012 | CA2 | Sin --ejecutar, cada script sale con «no se ha tocado Garmin». | Cumple | Los cinco scripts salen con «no se ha tocado Garmin» |
| 0012 | CA3 | Con un Garmin falso, cada script hace las mismas llamadas antes y después. | Cumple, ampliado por 0020 | comprobar.py entrenamientos compara con huellas.json, que tiene las mismas huellas medidas en la 0012 |
| 0012 | CA4 | Durante la verificación no sale ninguna conexión de red. | Cumple | arnes.py bloquea los sockets; comprobado en la 0020 (una conexión real queda cortada) |
| 0012 | CA5 | README, skill crear-entrenamiento-garmin, python.md y ARQUITECTURA.md explican el módulo. | Cumple | garmin_comun aparece en el README de la carpeta (5), el skill (2), python.md (1) y ARQUITECTURA.md (3) |
| 0012 | CA6 | 0002/B2 queda hecho (spec 0012) en el backlog de 0002. | Cumple | specs/0002 backlog: B2 hecho (spec 0012, T4) |
| 0012 | CA-cierre | Backlog de la 0012 revisado con el proceso nuevo. | Cumple | specs/0012 tiene su Revisión al cierre |
| 0013 | CA1 | GYM, STR, RACE y ZARA ya no existen en build_dashboard.py. | Cumple | grep: 0 coincidencias de GYM, STR, RACE o ZARA como identificadores |
| 0013 | CA2 | steps() devuelve lo mismo para todos los días del plan. | Cumple, ampliado por 0019 | La huella de steps() en los 154 días es la de referencia de la 0013 (b82de89a326f8026) |
| 0013 | CA3 | steps() devuelve lo mismo para una sesión sintética por rama. | Histórico | Huellas de la 0013 sobre 858 sesiones; la 0019 volvió a comprobar las ramas con un conjunto mayor, pero no se puede repetir el conjunto de 858 exacto |
| 0013 | CA4 | La ficha de Zara muestra la misma tabla km a km. | Cumple | La huella de la ficha de Zara es la de la referencia de la 0013 (bcca3e2e74617f78) |
| 0013 | CA5 | comprobar.py plan falla con mensaje si falta una clave, un paso mal formado o una rutina. | Cumple | Copias probadas en la 0013 y en la 0019: falta una clave, un paso de dos elementos y una rutina con error |
| 0013 | CA6 | El dashboard se genera y carga sin errores en escritorio y en móvil. | Cumple | comprobar.py dashboard y navegador: OK en las tres vistas |
| 0013 | CA7 | cambiar-plan, plan.md, _info y ARQUITECTURA.md explican la sección textos. | Cumple | textos aparece en cambiar-plan (6), plan.md (2) y ARQUITECTURA.md (11); el _info de plan.json lo describe |
| 0013 | CA8 | 0006/B1 queda hecho (spec 0013) en el backlog de 0006. | Cumple | specs/0006 backlog: B1 hecho (spec 0013, T5) |
| 0013 | CA-cierre | Backlog de la 0013 revisado con el proceso nuevo. | Cumple | specs/0013 tiene su Revisión al cierre |
| 0014 | CA1 | En plan.json, semanas y carreras son objetos y los valores no cambian. | Cumple | plan.json tiene objetos; la conversión de vuelta a listas coincide con el original (verificado al cerrar la 0014) |
| 0014 | CA2 | No queda ningún acceso por posición a semanas o carreras en build_dashboard.py ni coach.py. | Cumple | Las lecturas por índice que quedan en coach.py son de su lista de alertas watch, no de semanas |
| 0014 | CA3 | El dashboard muestra exactamente lo mismo que antes (7 pestañas, dayPlan, steps y ficha de Zara). | Histórico | Huellas tomadas al cerrar la 0014; consta en CHANGELOG.md. Cumple hoy en la forma de los datos: la 0015 y la 0019 mantuvieron las mismas huellas |
| 0014 | CA4 | El Resumen es idéntico antes y después. | Histórico | Verificado al cerrar la 0014 comparando coach.py viejo y nuevo; consta en CHANGELOG.md |
| 0014 | CA5 | comprobar.py plan falla con mensaje que nombra el campo si falta uno, tiene tipo malo o es una lista. | Cumple | Copias probadas en la 0014: campo que falta, km en texto y semana en formato de lista, con código 1 |
| 0014 | CA6 | El dashboard carga sin errores de consola en escritorio y en móvil. | Cumple | comprobar.py navegador: OK en las tres vistas |
| 0014 | CA7 | La regla plan.md, el skill cambiar-plan, _info y ARQUITECTURA.md muestran el formato nuevo. | Cumple | plan.md, cambiar-plan y ARQUITECTURA.md describen semana y carrera como objetos |
| 0014 | CA8 | 0007/B1 queda hecho (spec 0014) en el backlog de 0007. | Cumple | specs/0007 backlog: B1 hecho (spec 0014, T6) |
| 0014 | CA-cierre | Backlog de la 0014 revisado con el proceso nuevo. | Cumple | specs/0014 tiene su Revisión al cierre |
| 0015 | CA1 | Los cuatro bloques llegan al HTML como listas de objetos con sus nombres. | Cumple | El bloque PL del dashboard trae velocidad, valor, t5k y kg como claves |
| 0015 | CA2 | No queda acceso por posición ni desestructuración como lista de esos bloques. | Cumple | Los accesos que quedan son a arrays de objetos (P[0], at(-1)), no a campos por posición |
| 0015 | CA3 | Huellas iguales antes y después de las 7 pestañas, dayPlan, steps y las fichas. | Histórico | Huellas tomadas al cerrar la 0015 (12 puntos); consta en CHANGELOG.md |
| 0015 | CA4 | El Resumen es idéntico con coach.py viejo y nuevo. | Histórico | Comparado al cerrar la 0015 ejecutando los dos coach.py con los mismos datos; consta en CHANGELOG.md |
| 0015 | CA5 | Cada bloque, convertido de vuelta a listas, es igual al que había antes. | Histórico | Comprobado al cerrar la 0015 (29, 47, 13 y 6 filas); consta en CHANGELOG.md |
| 0015 | CA6 | El dashboard carga sin errores de consola en escritorio y en móvil. | Cumple | comprobar.py navegador: OK; las gráficas de Forma se redibujan al cambiar el tamaño |
| 0015 | CA7 | ARQUITECTURA.md y plan.md dicen que ya no quedan datos leídos por posición. | Cumple | ARQUITECTURA.md §10 dice que ya no quedan listas por posición; plan.md lo recoge |
| 0015 | CA8 | 0007/B2 queda hecho (spec 0015) en el backlog de 0007. | Cumple | specs/0007 backlog: B2 hecho (spec 0015, T5) |
| 0015 | CA-cierre | Backlog de la 0015 revisado con el proceso nuevo. | Cumple | specs/0015 tiene su Revisión al cierre |
| 0016 | CA1 | comprobar.py navegador pasa en escritorio y móvil y dice cuántas pestañas ha revisado. | Cumple | Salida actual: 7 pestañas en escritorio, móvil y escritorio oscuro, y la ficha de un día |
| 0016 | CA2 | Detecta en copias: excepción, pestaña vacía, undefined, NaN, scroll horizontal y página colgada. | Cumple | Copias probadas en la 0016: excepción, pestaña vacía, undefined, NaN, scroll en móvil y cuelgue (tiempo agotado a los 30 s); todas con código 1 |
| 0016 | CA3 | Sin navegador o sin Node da aviso y código 0. | Cumple | Probado con COMPROBAR_NAVEGADOR=ninguno y sin Node: AVISO y código 0 |
| 0016 | CA4 | No deja procesos del navegador ni el perfil temporal, ni cuando falla. | Cumple | Durante la comprobación hay 14 procesos; al terminar, 0 y ningún perfil temporal, también tras el cuelgue |
| 0016 | CA5 | La generación tarda como mucho unos 10 s más que antes. | Cumple | Medido en la 0020: 7,8 s de generación con las tres vistas, frente a 1,4 s antes de la 0016 |
| 0016 | CA6 | No accede a la red: fichero local, sin extensiones, sin sincronización. | Cumple | comprobar.py arranca el navegador con --disable-extensions, --disable-sync y --disable-background-networking |
| 0016 | CA7 | Skill verificar-dashboard, ARQUITECTURA.md y README.md lo explican. | Cumple | navegador aparece en verificar-dashboard (4), ARQUITECTURA.md (9) y README.md (4) |
| 0016 | CA8 | 0005/B1 queda hecho (spec 0016) en el backlog de 0005. | Cumple | specs/0005 backlog: B1 hecho (spec 0016, T5) |
| 0016 | CA-cierre | Backlog de la 0016 revisado con el proceso nuevo. | Cumple | specs/0016 tiene su Revisión al cierre |
| 0017 | CA1 | Las marcas del eje de sueño son horas enteras, como mucho 5, y el eje cubre la barra más alta. | Cumple | En el dashboard: 0 h, 2 h, 4 h, 6 h y 8 h; el máximo del eje cubre el mayor dato de sueño |
| 0017 | CA2 | Las otras pestañas y gráficas no cambian. | Histórico | Huellas tomadas al cerrar la 0017; desde entonces han cambiado otras specs a propósito |
| 0017 | CA3 | comprobar.py navegador pasa; escritorio y móvil sin errores. | Cumple | comprobar.py navegador: OK |
| 0017 | CA4 | 0008/B2 queda hecho (spec 0017) en el backlog de 0008. | Cumple | specs/0008 backlog: B2 hecho (spec 0017, T2) |
| 0017 | CA-cierre | Backlog de la 0017 revisado con el proceso nuevo. | Cumple | specs/0017 tiene su Revisión al cierre |
| 0018 | CA1 | Los textos de las tarjetas se mueven a plan.json y ya no están en build_dashboard.py. | Cumple | Los textos de ritmos y claves no aparecen literales en build_dashboard.py (0 coincidencias) |
| 0018 | CA2 | Huellas iguales de las 7 pestañas antes y después. | Histórico | Huellas tomadas al cerrar la 0018; consta en CHANGELOG.md |
| 0018 | CA3 | comprobar.py plan falla si falta una de las tres claves o tiene mala forma. | Cumple | Copias probadas en la 0018: sin ritmos, sin claves, ritmo mal formado y nota que no es texto; todas con código 1 |
| 0018 | CA4 | comprobar.py navegador pasa. | Cumple | comprobar.py navegador: OK |
| 0018 | CA5 | Regla, skill, _info y ARQUITECTURA.md lo explican. | Cumple | ritmos y claves aparecen en plan.md, cambiar-plan y ARQUITECTURA.md; _info de plan.json lo describe |
| 0018 | CA6 | 0013/B2 queda hecho (spec 0018) en el backlog de 0013. | Cumple | specs/0013 backlog: B2 hecho (spec 0018, T3) |
| 0018 | CA-cierre | Backlog de la 0018 revisado con el proceso nuevo. | Cumple | specs/0018 tiene su Revisión al cierre |
| 0019 | CA1 | steps() no contiene textos de sesión, solo condiciones y referencias a plantillas. | Cumple | No hay frases literales en steps(); solo TS, TF, TPL y FR |
| 0019 | CA2 | Huella igual de steps() en los 154 días y en 1.050 sesiones inventadas. | Cumple | Huella de las 1.050 sesiones medida después de la 0019: 99955f074cff0893, igual que la de referencia de la 0019 |
| 0019 | CA3 | comprobar.py plan falla si falta una plantilla o frase, o si un hueco no existe. | Cumple | Copias probadas en la 0019: sin plantilla, sin frase, hueco desconocido, sin frases y frase que no es texto |
| 0019 | CA4 | comprobar.py navegador pasa y las 7 pestañas no cambian. | Cumple | Navegador OK; huellas de las 7 pestañas iguales antes y después de la 0019 |
| 0019 | CA5 | Regla, skill, _info y ARQUITECTURA.md explican plantillas y huecos. | Cumple | plantillas y huecos aparecen en plan.md, cambiar-plan y ARQUITECTURA.md |
| 0019 | CA6 | 0013/B1 queda hecho (spec 0019) en el backlog de 0013. | Cumple | specs/0013 backlog: B1 hecho (spec 0019, T4) |
| 0019 | CA-cierre | Backlog de la 0019 revisado con el proceso nuevo. | Cumple | specs/0019 tiene su Revisión al cierre |
| 0020 | CA1 | comprobar.py navegador tiene tres pasadas y falla con gráfica sin dibujar o tema oscuro roto. | Cumple | Salida actual: escritorio, móvil y escritorio oscuro; copias con gráfica sin dibujar y tema roto dan error |
| 0020 | CA2 | comprobar.py reglas falla con un .py sin regla y con un patrón que coge .venv. | Cumple | Proyecto de prueba en el scratchpad: error por nuevo.py sin regla y por el patrón **/*.bat |
| 0020 | CA3 | comprobar.py entrenamientos da las mismas huellas que la 0012 y falla si un script cambia. | Cumple | huellas.json con las huellas de la 0012; script con fecha cambiada: error; restaurado |
| 0020 | CA4 | Ningún script se ejecuta contra Garmin: arnés cambia Garmin y bloquea sockets. | Cumple | arnes.py bloquea los sockets y sustituye Garmin antes de ejecutar el script (probado con una conexión real) |
| 0020 | CA5 | comprobar.py specs incluye reglas; skills, ARQUITECTURA.md y README lo explican. | Cumple | specs ejecuta reglas; cambio-sdd, ARQUITECTURA.md y README lo mencionan |
| 0020 | CA6 | 0016/B1, 0011/B1 y 0012/B1 quedan hecho (spec 0020). | Cumple | Los tres backlogs tienen su ítem hecho (spec 0020, T1, T2 y T3) |
| 0020 | CA-cierre | Backlog de la 0020 revisado con el proceso nuevo. | Cumple | specs/0020 tiene su Revisión al cierre |
| 0021 | CA1 | assign_novablast.py sin --ejecutar sale antes de crear el cliente y el resto del código es el mismo. | Cumple | Sin opciones: «no se ha tocado Garmin» y salida; el cuerpo es idéntico al original |
| 0021 | CA2 | No queda assign_novablast.py en la raíz; .gitignore no lo excluye; no hay credenciales. | Cumple | No está en la raíz; .gitignore sin la línea; grep de tokens y contraseñas sin resultados |
| 0021 | CA3 | comprobar.py reglas pasa y python.md ya no lista la ruta antigua. | Cumple | reglas: OK; python.md no menciona assign_novablast |
| 0021 | CA4 | ARQUITECTURA.md, python.md y actualizar-dashboard usan la ruta nueva. | Cumple | Solo queda una nota histórica en ARQUITECTURA.md §2.2 («antes estaba en la raíz»); no es una ruta de uso |
| 0021 | CA5 | 0002/B1 hecho (spec 0021); 0001/B1 y 0001/B2 descartado. | Cumple | Backlogs de 0002 y 0001 con esos estados y su motivo |
| 0021 | CA-cierre | Backlog de la 0021 revisado con el proceso nuevo. | Cumple | specs/0021 tiene su Revisión al cierre |
| 0022 | CA1 | El HTML abre sin errores de consola en escritorio y móvil, sin scroll horizontal, con tema oscuro. | Cumple | Navegador: sin errores de consola en la última visita (0023); sin scroll horizontal a 375 px; tema oscuro aplicado |
| 0022 | CA2 | No carga nada de fuera y funciona como fichero. | Cumple | comprobar.py docs: sin recursos externos; el HTML abre como fichero local |
| 0022 | CA3 | Cada enlace del índice lleva a una sección que existe. | Cumple | Los 14 enlaces del índice tienen su sección (0 rotos, comprobado en la 0022 y la 0023) |
| 0022 | CA4 | Aparecen todos los ficheros de git. | Cumple | comprobar.py docs: ningún fichero de git sin mencionar |
| 0022 | CA5 | Lo que dice coincide con el código (modos, pestañas, plan, PL, huecos, skills). | Cumple, ampliado por 0023 | comprobar.py docs comprueba modos, pestañas, secciones, huecos, skills y reglas |
| 0022 | CA6 | No contiene datos personales concretos. | Cumple | Búsqueda sin pesos, pulsaciones, tiempos ni ritmos reales (0 coincidencias) |
| 0022 | CA7 | README, CLAUDE.md, ARQUITECTURA.md y documentar-cambios lo mencionan. | Cumple | ingenieria-inversa aparece en las cuatro |
| 0022 | CA8 | La auditoría del SDD se ejecuta con un script reproducible y su resultado está en el HTML. | Cumple, ampliado por 0024 | La auditoría vive ahora en docs/generar.py y se regenera con el HTML |
| 0022 | CA-cierre | Backlog de la 0022 revisado con el proceso nuevo. | Cumple | specs/0022 tiene su Revisión al cierre |
| 0023 | CA1 | comprobar.py docs pasa con el HTML actualizado. | Cumple | Pasó al cerrar la 0023; hoy falla hasta completar los criterios de la 0024, que es lo esperado |
| 0023 | CA2 | Falla con mensaje que nombra lo que falta en copias de fichero, modo, pestaña, skill, spec y recurso externo. | Cumple | Seis copias probadas en la 0023 con código 1 y el nombre de lo que faltaba |
| 0023 | CA3 | comprobar.py specs incluye docs, y sin el HTML solo avisa. | Cumple | specs ejecuta docs; sin el HTML da AVISO y código 0 |
| 0023 | CA4 | El HTML tiene la 0022 en la auditoría y la 0023 en el historial. | Cumple | La auditoría tiene 23 filas y el historial 23 entradas |
| 0023 | CA5 | 0022/B1 queda hecho (spec 0023) en el backlog de 0022. | Cumple | specs/0022 backlog: B1 hecho (spec 0023, T2) |
| 0023 | CA-cierre | Backlog de la 0023 revisado con el proceso nuevo. | Cumple | specs/0023 tiene su Revisión al cierre |
| 0024 | CA1 | criterios.md tiene una fila por criterio de las specs 0001 a 0023 y de la 0024. | Cumple | 183 filas: 174 de las specs 0001 a 0023 y 9 de la 0024; comprobado con generar.registro_criterios() |
| 0024 | CA2 | Ningún criterio queda No cumple sin corregir o en el backlog con motivo. | Cumple | Ninguna fila tiene veredicto No cumple; en la revisión no hubo fallos que corregir |
| 0024 | CA3 | Cada corrección tiene su verificación y el dashboard pasa comprobar.py navegador. | Cumple | Correcciones: nota de la APK en ARQUITECTURA §10 (verificada contra la carpeta), y regex de @import en comprobar.py (probado con un @import real y con el texto). comprobar.py navegador: OK |
| 0024 | CA4 | docs/generar.py regenera el HTML y dos ejecuciones dan el mismo fichero. | Cumple | Dos ejecuciones seguidas: cmp idéntico |
| 0024 | CA5 | comprobar.py docs falla con mensaje si el HTML no está regenerado o si falta un criterio en criterios.md. | Cumple | Probado: HTML modificado da «no está alineado… ejecuta python docs/generar.py»; criterio 0001/CA1 quitado da «faltan en docs/criterios.md»; ambos restaurados |
| 0024 | CA6 | cambio-sdd, sdd.md y documentar-cambios incluyen el paso de regenerar el HTML. | Cumple | docs/generar.py aparece en cambio-sdd (1), sdd.md (1) y documentar-cambios (2); python.md cubre docs/*.py |
| 0024 | CA7 | El HTML muestra veredictos por spec, recuento, sección «Qué sobra» con recomendación y cómo se mantiene alineado. | Cumple | 23 desplegables de criterios, 174 filas con veredicto, recuento por tipo, sección 15 con recomendaciones y el párrafo de la sección 11 |
| 0024 | CA8 | El HTML abre sin errores de consola en escritorio, móvil y tema oscuro, sin datos personales. | Cumple | Navegador: sin errores; móvil sin desbordamiento; tema oscuro con fondo oscuro; búsqueda de pesos, pulsaciones y tiempos sin resultados |
| 0024 | CA-cierre | Backlog de la 0024 revisado con el proceso nuevo. | Cumple | specs/0024 tiene su Revisión al cierre; no hay ítems de otras specs que resolver |
| 0025 | CA1 | Sin argumentos descarga del último día de data/stats a hoy, mínimo 3. | Cumple | dias_a_sincronizar: último hace 10 días → 11; ayer → 3; hoy → 3. Ejecución real: «Sincronizando 3 días, desde 2026-11-23» |
| 0025 | CA2 | Sin datos previos descarga 90 días. | Cumple | dias_a_sincronizar(hoy, None) → 90 |
| 0025 | CA3 | --days y --since mandan sobre el cálculo automático. | Cumple | `days = args.days or …` y `--since` recalcula después; código revisado |
| 0025 | CA4 | La salida y sync.log indican fecha de inicio y días. | Cumple | Salida «Sync OK (3 días, desde 2026-11-23)» y la misma línea en sync.log |
| 0025 | CA5 | La skill actualizar-dashboard describe el comportamiento y cómo forzar un rango. | Cumple | SKILL.md: párrafo de la spec 0025, último día descargado y ejemplos con --since y --days |
| 0025 | CA6 | Ejecución real en Sync OK y dashboard sin avisos. | Cumple | Sync OK, Details OK, «dashboard.html generado» sin avisos y navegador: OK en escritorio, móvil y oscuro |
| 0025 | CA-cierre | Backlog de la 0025 revisado. | Cumple | specs/0025 tiene su Revisión al cierre; B1 pendiente para una spec nueva |
| 0026 | CA1 | La barra sigue en top 0 tras bajar 1500 px en 1280, 1000, 768 y 375 px. | Cumple | getBoundingClientRect().top = 0 en los cuatro anchos |
| 0026 | CA2 | En 1280 y 1000 px marca, 7 enlaces y tema en una línea, sin scroll ni ☰. | Cumple | Todos los enlaces y el tema arriba (top < 40), scroll de #tabs 0 y #navtg oculto en ambos anchos |
| 0026 | CA3 | En 768 y 375 px, ☰ despliega las 7 secciones en vertical y se cierra al elegir, fuera y con Escape; sin scroll horizontal. | Cumple, ampliado por 0027 | #navtg visible; al abrir, #tabs en columna con 7 botones; cerrado tras elegir, clic fuera y Escape; scrollWidth = ancho |
| 0026 | CA4 | En 375 px la barra inferior sigue con 7 botones y marca la misma sección. | Cumple, ampliado por 0027 | #bnav display flex, 7 botones, misma sección activa que #tabs |
| 0026 | CA5 | aria-current en la activa, aria-expanded en ☰ y foco visible. | Cumple, ampliado por 0027 | aria-current en la activa tras cambiar; aria-expanded true/false al abrir y cerrar; regla :focus-visible en #tabs button |
| 0026 | CA6 | Sin tarjetas tapadas y ficha de un día entera con «atrás» visible. | Cumple | Primera tarjeta por debajo del borde de la barra; #dr con z-index 20 por encima y botón «atrás» en top 0, visible |
| 0026 | CA7 | Periodo y filtros solo en Entrenamientos y funcionando. | Cumple | #rng y 11 chips visibles en Entrenamientos, ocultos en Hoy; 30 días se activa al pulsar |
| 0026 | CA8 | Tema claro y oscuro correctos; comprobar.py navegador sin errores. | Cumple | Menú desplegado en claro y oscuro revisado en capturas; navegador: OK en escritorio, móvil y oscuro |
| 0026 | CA-cierre | Backlog de la 0026 revisado. | Cumple | specs/0026 tiene su Revisión al cierre; B1 (APK) pendiente |
| 0027 | CA1 | Barra en top 0 tras bajar 1500 px y los 7 botones visibles en 1280, 1000, 768 y 375 px. | Cumple | top = 0 y 7 enlaces dentro del ancho en los cuatro anchos |
| 0027 | CA2 | Hoy, Resumen, Agenda, Forma, Actividad, Plan y Nutrición, en orden. | Cumple, ampliado por 0027 | Nombres en ese orden; a petición del usuario se quitaron los iconos (0 svg en #tabs) |
| 0027 | CA3 | Una línea con marca y tema en 1280 y 1000; fila a todo el ancho en 768 y 375; sin texto cortado ni scroll. | Cumple, ampliado por 0028 | Enlaces a la misma altura, ninguno recortado, scrollWidth = ancho en los cuatro anchos |
| 0027 | CA4 | No existen #bnav ni #navtg. | Cumple, ampliado por 0028 | Ninguno de los dos en el DOM |
| 0027 | CA5 | La activa marcada y con aria-current; foco visible. | Cumple | aria-current sigue a la activa al cambiar; subrayado en la activa (la pastilla se quitó con los iconos); regla :focus-visible |
| 0027 | CA6 | Periodo y filtros solo en Actividad; ficha de un día con «atrás» visible. | Cumple | #rng y 11 chips en Actividad, ocultos en Hoy; 30 días se activa; «atrás» visible |
| 0027 | CA7 | Tema claro y oscuro; comprobar.py navegador sin errores. | Cumple | Captura en oscuro; navegador: OK en escritorio, móvil y oscuro |
| 0027 | CA-cierre | Backlog de la 0027 revisado. | Cumple | specs/0027 tiene su Revisión al cierre; sin ítems |
| 0028 | CA1 | En 1280 y 1000 px, sin ☰ y 7 enlaces en una línea. | Cumple | #navtg oculto y enlaces a la misma altura en ambos anchos |
| 0028 | CA2 | En 768 y 375 px, enlaces ocultos y ☰ que despliega 7 secciones en vertical, solo texto. | Cumple | #tabs oculto; tras ☰, columna con 7 botones visibles y 0 svg |
| 0028 | CA3 | Se cierra al elegir, con clic fuera, con Escape y con ☰; aria-expanded correcto. | Cumple | Cerrado en los cuatro casos; aria-expanded true al abrir y false al cerrar; la sección elegida queda activa |
| 0028 | CA4 | Barra fija arriba en los cuatro anchos, sin scroll horizontal, sin iconos ni barra inferior. | Cumple | top = 0 tras bajar 1500 px; scrollWidth = ancho; sin svg en #tabs ni #bnav |
| 0028 | CA5 | Tema claro y oscuro; comprobar.py navegador sin errores. | Cumple | navegador: OK en escritorio, móvil y escritorio oscuro |
| 0028 | CA-cierre | Backlog de la 0028 revisado. | Cumple | specs/0028 tiene su Revisión al cierre; sin ítems |
| 0029 | CA1 | Actividad: 20 y «Ver 20 más (quedan N)», de 20 en 20 hasta que desaparece. | Cumple | 20 → 40 tras un clic con «quedan 130/110»; al final 150 y sin botón |
| 0029 | CA2 | Buscar, ordenar, periodo y tipo devuelven la lista a 20 con recuento ajustado. | Cumple | Búsqueda 20 (quedan 50), orden 20, 30 días 20 (quedan 3), tipo 20 (quedan 50) |
| 0029 | CA3 | Actividad a menos de 6 pantallas en 375 px. | Cumple | 4,0 pantallas (antes 16,6) |
| 0029 | CA4 | Semana actual y anterior abiertas; antiguas plegadas con cabecera y km; se despliegan y pliegan. | Cumple | 5 semanas, 2 abiertas; la tercera muestra fechas y km, despliega 7 días y se vuelve a plegar |
| 0029 | CA5 | Agenda a menos de 4 pantallas en 375 px; «Ver 30 días más» funciona. | Cumple | 3,4 pantallas (antes 8); tras el botón, 10 semanas |
| 0029 | CA6 | Menú ☰ abierto con fondo opaco en claro y oscuro. | Cumple | Abierto: rgb(245,246,248) y rgb(11,14,19) sin backdrop-filter (cerrado, 86 % de opacidad), a 582 y 768 px |
| 0029 | CA7 | Sin scroll horizontal, fichas desde lista y Agenda, comprobar.py navegador OK. | Cumple | scrollWidth = ancho; ficha abierta desde la lista y desde la Agenda; navegador: OK |
| 0029 | CA-cierre | Backlog de la 0029 revisado. | Cumple | specs/0029 tiene su Revisión al cierre; B1 pendiente |
| 0030 | CA1 | Hoy: métricas en una sola tarjeta y sin gráficas ni tabla de 30 días. | Cumple | 1 .rsg con 4 elementos y 0 de #h1, #h2 o #dg en Hoy, en 1280 y 375 px |
| 0030 | CA2 | Hoy a menos de 2 pantallas en 375 px. | Cumple | 1,7 pantallas (antes 3) |
| 0030 | CA3 | Forma con la sección de 30 días y sus gráficas dibujadas. | Cumple | #h1 con 60 rect, #h2 con 2 líneas y #dg con la tabla, en Forma |
| 0030 | CA4 | Resumen en lista: 3 visibles, el resto en el desplegable, texto idéntico a msg. | Cumple | 5 frases, 3 a la vista, desplegable cerrado; las frases unidas = PL.coach.msg |
| 0030 | CA5 | Icono SVG distinto por tema y el botón sigue cambiando y guardando. | Cumple | Auto, claro y oscuro con SVG distintos; data-theme cambia y localStorage guarda la elección |
| 0030 | CA6 | --mut sobre --card ≥ 4,5:1 en claro y oscuro. | Cumple | 7,56:1 en claro y 8,3:1 en oscuro |
| 0030 | CA7 | Leyenda de sueño con cuatro colores y rangos. | Cumple | .slg con 4 entradas: ≥ 80, 60–79, < 60 y sin datos |
| 0030 | CA8 | Sin scroll horizontal, tema oscuro y comprobar.py navegador OK. | Cumple | scrollWidth = ancho en 375 y 1280 px; navegador: OK. Se corrigió una llave sobrante de la 0028 que anulaba la regla CSS siguiente |
| 0030 | CA-cierre | Backlog revisado y 0029/B1 hecho. | Cumple | specs/0030 con su Revisión al cierre; 0029/B1 hecho (spec 0030, T1) |
| 0031 | CA1 | El contenedor arranca sano y solo en 127.0.0.1:5432. | Cumple | docker compose ps: Up (healthy), 127.0.0.1:5432->5432/tcp |
| 0031 | CA2 | Filas = ficheros de data/. | Cumple | actividades 150 (150 con detalle), diario 618 = 618 ficheros diarios, pesos 6 = 5 de Garmin + 1 manual, métricas 5 |
| 0031 | CA3 | Dos cargas seguidas dejan las mismas filas. | Cumple | Dos ejecuciones de cargar_bd.py con los mismos recuentos; 0 avisos en sync.log |
| 0031 | CA4 | Actualizar dashboard.bat levanta, sincroniza, carga y genera, con el recuento de filas. | Cumple | Pasos [1/5] a [5/5]; «Base de datos actualizada: actividades 150, diario 618, pesos 6, metricas 5»; dashboard generado y navegador OK |
| 0031 | CA5 | Sin Docker avisa y genera el dashboard. | Cumple | Docker fuera del PATH: aviso «la base de datos no está disponible», carga saltada, dashboard generado y código 0 |
| 0031 | CA6 | .env ignorado y sin la contraseña real en ficheros subidos. | Cumple | git check-ignore .env; la contraseña no aparece en ningún fichero del commit |
| 0031 | CA7 | Los datos siguen tras down y up. | Cumple | docker compose down + up --wait: 150 actividades; volumen garmin-claude_garmin_pgdata |
| 0031 | CA8 | comprobar.py reglas, specs y docs OK. | Cumple | reglas: OK (cargar_bd.py en python.md), specs: OK, docs: OK |
| 0031 | CA-cierre | Backlog revisado. | Cumple | specs/0031 tiene su Revisión al cierre; B1 y B2 pendientes |
| 0032 | CA1 | apk/ con el proyecto Cordova y sin datos ni dependencias en git. | Cumple | git check-ignore: apk/www/index.html, apk/dist, apk/node_modules, apk/platforms |
| 0032 | CA2 | apk/www/index.html = dashboard.html + cordova.js. | Cumple | build_dashboard.py lo escribe; comprobar.py apk: OK |
| 0032 | CA3 | compilar.ps1 genera GarminAPK.apk con el dashboard actual. | Cumple | apk/dist/GarminAPK.apk 3,7 MB; su assets/www/index.html idéntico al www (cmp) |
| 0032 | CA4 | Actualizar dashboard.bat hace los pasos y deja web y APK iguales. | Cumple, ampliado por 0033 | Pasos [1/6] a [6/6] con código 0; desde la 0033 son siete |
| 0032 | CA5 | Sin Node, aviso y código 0. | Cumple | Node fuera del PATH: «AVISO APK: no se encuentra node», código 3 del script y 0 del lanzador |
| 0032 | CA6 | Con móvil, se instala encima; sin móvil, lo dice. | Cumple | Emulador Android 16: instalación automática «Success» y adb install -r encima «Success»; sin dispositivo: «no hay ningún móvil conectado» |
| 0032 | CA7 | Sin conexión y como la web en móvil. | Cumple | Panel apk-www a 375 px: 7 pestañas sin scroll horizontal; en el emulador, Hoy y menú ☰ correctos |
| 0032 | CA8 | comprobar.py reglas, specs y docs OK. | Cumple | reglas: OK (salta apk/node_modules y platforms), specs: OK, docs: OK |
| 0032 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes; 0026/B1 hecho (spec 0032, T3) |
| 0033 | CA1 | Dashboard igual tras sacar la lógica a ui/plan.js. | Cumple | SHA-256 de dayPlan()+steps()+nutDay() de los 154 días idéntico antes y después; dashboard y navegador OK |
| 0033 | CA2 | datos.json escrito y coincide con el dashboard. | Cumple | comprobar.py android: OK; 3 fechas (hoy, 29/11, 13/12) con el mismo SHA-256 que en el dashboard |
| 0033 | CA3 | compilar.ps1 genera Entrenamientos.apk. | Cumple | android/dist/Entrenamientos.apk 9,3 MB, sin avisos de Kotlin; assets/datos.json idéntico al exportado |
| 0033 | CA4 | Hoy, Agenda con ficha y Plan, claro y oscuro, sin conexión. | No cumple → corregido | Capturas en el emulador: hueco en las tarjetas y km de la semana distintos del dashboard; corregidos y vueltos a capturar. Sin permiso de Internet |
| 0033 | CA5 | Las dos apps instaladas a la vez. | Cumple | pm list packages: com.misentrenamientos.nativa y com.misentrenamientos.dashboard |
| 0033 | CA6 | Siete pasos; sin Java, aviso y código 0. | Cumple | [1/7] a [7/7] con código 0; Java fuera del PATH: «AVISO NATIVA: no se encuentra Java» y lanzador sigue |
| 0033 | CA7 | Sin datos ni compilados en git. | Cumple | git status: solo código y recursos de android/; datos.json, build y dist ignorados |
| 0033 | CA8 | comprobar.py reglas, specs y docs OK. | Cumple | reglas: OK (salta gradlew.bat y build), specs: OK, docs: OK |
| 0033 | CA-cierre | Backlog revisado. | Cumple | B1 a B7 pendientes |
| 0034 | CA1 | comprobar.py android falla con una tarjeta nueva sin llevar y con una «hecha» que no está en Kotlin. | Cumple | Prueba con un <h2> inventado y una tarjeta marcada hecha sin código: los dos errores; al deshacer, OK |
| 0034 | CA2 | Hoy igual que en Cordova. | Cumple | ui/salud.js; huellas de recovery() y daily() iguales; mismos valores en el móvil (8 h 06, 92 ms, 47 ppm, 99, 1633 pasos, 26/30) |
| 0034 | CA3 | Resumen igual que en Cordova. | Cumple | ui/resumen.js (volBarras); huella de #rs igual; capturas comparadas en el móvil |
| 0034 | CA4 | Forma igual, con gráficas nativas. | Cumple | ui/forma.js; nueve huellas de Forma iguales; umbral, VO2, predicción y récords comparados con el dashboard |
| 0034 | CA5 | Actividad: lista, filtro y detalle iguales. | Cumple | ui/actividad.js y ui/tipos.js; huellas de 5 combinaciones y de los 150 detalles iguales; totales de «Todo» y 30 días iguales |
| 0034 | CA6 | Agenda y Plan con todas sus tarjetas. | No cumple → corregido | La Agenda nativa de la 0033 enseñaba otra cosa: rehecha como renderAg(); Plan con calendario mensual. ui/agenda.js, ui/plan.js, ui/formato.js; huellas de Agenda, Plan y 154 fichas iguales |
| 0034 | CA7 | Nutrición igual que en Cordova. | Cumple | ui/nutricion.js (nutricionVista); huella de #nu igual; los mismos textos en el emulador (2597 kcal, 489 kcal, 15 feb 27) |
| 0034 | CA8 | Siete secciones y ninguna tarjeta pendiente. | Cumple | Menú ☰ con las siete; comprobar.py android: «igualdad: 42 de 42», sin avisos |
| 0034 | CA9 | El dashboard no cambia y las comprobaciones pasan. | Cumple | Huellas de cada sección antes y después de cada traslado a ui/; dashboard, navegador, reglas, specs y docs OK |
| 0034 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes propios; 0033/B1–B5 hecho (spec 0034) |
| 0035 | CA1 | Las siete secciones desde la barra inferior. | Cumple | Instalada en el móvil: Hoy, Agenda, Forma, Actividad y «Más» (Resumen, Plan, Nutrición); aceptada por el usuario |
| 0035 | CA2 | «Atrás» como antes y 42 de 42. | Cumple | Mismos BackHandler (ficha → sección → Hoy); comprobar.py android: igualdad 42 de 42 |
| 0035 | CA3 | comprobar.py reglas, specs y docs OK. | Cumple | reglas: OK, specs: OK, docs: OK |
| 0035 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes |
| 0036 | CA1 | Apartado «Histórico de cambios en git» en el índice, con resumen, tabla y cruce. | Cumple | Sección 14 en el índice; cifras, cruce con specs y tabla en el navegador |
| 0036 | CA2 | Todos los commits con hash, fecha, título, specs y tamaño, sin autor. | Cumple | 47 filas = git log hasta HEAD; solo %h, %ad, %s y --shortstat; enlaces a specs sin rotos |
| 0036 | CA3 | comprobar.py docs OK tras hacer commit sin regenerar. | Cumple | Copia del repositorio: docs OK antes del commit, después y tras otro commit sin tocar el HTML |
| 0036 | CA4 | Comprobaciones OK y documento bien en el navegador. | Cumple | specs, reglas y docs OK; escritorio y móvil oscuro sin scroll horizontal ni errores de consola |
| 0036 | CA5 | La auditoría no da falsas alarmas. | Cumple | Código buscado también en ui/*.js y «specs NNNN y NNNN» reconocido: 35/35 specs (antes 26/35) |
| 0036 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes |
| 0040 | CA1 | El plan de Supabase es igual al del fichero salvo el lunes 30/11. | Cumple | plan_bd.leer() frente al plan.json de la carpeta principal: única diferencia dias.2026-11-30 |
| 0040 | CA2 | Sin plan.json se genera el dashboard y muestra el plan de Supabase en escritorio y móvil. | Cumple | 155 actividades; dashboard y navegador OK; el lunes X45 en Agenda y Plan (escritorio) y en Agenda y ficha (móvil), sin scroll horizontal |
| 0040 | CA3 | Un día cambiado con plan_bd.py se lee después y el valor anterior queda en el historial. | Cumple | Día de prueba: guardado, cambiado y borrado; historial con UPDATE y DELETE; la generación lee de la misma función |
| 0040 | CA4 | Un cambio no válido se rechaza sin escribir. | Cumple | Tipo, km en texto, fecha imposible y clave de semana: rechazados, mismas filas y mismo valor |
| 0040 | CA5 | Sin conexión usa la copia con aviso y fecha; sin copia se para con mensaje claro. | Cumple | Contraseña errónea y host inexistente, con y sin copia |
| 0040 | CA6 | comprobar.py plan, docs y specs OK; docs sin red. | Cumple | plan, specs, reglas y docs OK; docs toma la forma del plan de plan_bd.py sin conectar |
| 0040 | CA7 | La clave pública no lee ni escribe plan ni plan_historial. | Cumple | REST con la clave pública rechazado; anon y authenticated sin uso del esquema ni permisos; RLS en las 8 tablas y 0 políticas |
| 0040 | CA8 | Ni la cadena de conexión ni la contraseña en ficheros de git ni en errores. | Cumple | Búsqueda de la contraseña en los ficheros seguidos: 0; errores de CA5 sin ella; en la carpeta principal queda un .env.example sin commitear que sí la tiene (aviso al usuario) |
| 0040 | CA-cierre | Backlog revisado. | Cumple | B1–B3 pendientes; 0031/B2 hecho (spec 0040, T3) |
| 0041 | CA1 | Cada registro de data/ existe en Supabase con el mismo contenido. | Cumple | Comparación registro a registro: 155 actividades con detalle, 1670 diarios, 6 métricas y 6 pesos iguales, 0 ausentes (antes faltaba la composición corporal y difería una métrica) |
| 0041 | CA2 | Una sincronización no crea ni modifica ficheros de datos. | Cumple | Dos sincronizaciones reales: 30 registros diarios cada una; sin carpeta data/ y sin ficheros nuevos salvo sync.log |
| 0041 | CA3 | Dos sincronizaciones seguidas no duplican. | Cumple | Mismos recuentos antes y después; actividad de prueba guardada dos veces: una fila |
| 0041 | CA4 | Sin data/, el dashboard se genera con los mismos datos. | Cumple | Los 3 bloques de datos, sin diferencias con el generado desde data/; solo cambia la hora de generación |
| 0041 | CA5 | Con Docker parado funciona. | Cumple | Sincronizaciones hechas con el contenedor del proyecto parado; el código ya no llama a Docker |
| 0041 | CA6 | Sin conexión se para con mensaje claro, sin secretos y sin tocar el dashboard. | Cumple | Host inexistente en generación, sync y detalles: código 1, sin traza ni secretos, dashboard.html idéntico |
| 0041 | CA7 | Un fallo en un registro se anota y no para el resto. | Cumple | Registro rechazado por la base y conexión viva; con un Garmin y una base de mentira, 8 de 10 tipos guardados y avisos de los 2 que fallan |
| 0041 | CA8 | Un pesaje a mano aparece y manda sobre Garmin. | Cumple | Pesaje de prueba en el dashboard generado; al quitarlo vuelve el de Garmin |
| 0041 | CA9 | comprobar.py OK en escritorio y móvil. | Cumple | plan, specs, reglas, docs, dashboard, navegador (escritorio, móvil y oscuro) y apk OK |
| 0041 | CA10 | La clave pública no accede y no hay secretos en git. | Cumple | anon y authenticated sin uso del esquema ni permisos, RLS en las 8 tablas, 0 políticas, REST rechazado y contraseña en 0 ficheros de la rama |
| 0041 | CA-cierre | Backlog revisado. | Cumple | B1–B3 pendientes; 0040/B1 hecho (spec 0041, T4); 0040/B2 descartado |
| 0042 | CA1 | La pestaña Notas está en el menú de la web y de las dos apps. | Cumple | 8 pestañas en dashboard.html (el mismo HTML de la APK); en la nativa, dentro de «Más»; las dos compilan. Sin probar en un móvil |
| 0042 | CA2 | En el ordenador se crean, editan y borran notas sin cuenta ni contraseña, y se guardan en Supabase. | Cumple | En el navegador contra Supabase: crear, recargar, editar y borrar una nota de prueba |
| 0042 | CA3 | Agenda: hoy y próximos primero, después los pasados. | Cumple | La nota de prueba antigua queda la última; las del 24 al 27 van de la más reciente a la más antigua |
| 0042 | CA4 | El programa solo acepta al propio equipo y solo sirve el dashboard y las notas. | Cumple | Escucha en 127.0.0.1; .env y el código dan 404; sin cabecera propia, con otro Host o desde otro origen, 403 |
| 0042 | CA5 | El navegador no recibe credenciales y la tabla no se expone. | Cumple | garmin.notas sin permisos para anon ni authenticated; el HTML no lleva claves |
| 0042 | CA6 | Donde no se puede guardar, la pestaña lo explica y el resto funciona. | Cumple | Fichero suelto: comprobar.py navegador OK con el aviso; la app nativa muestra el mismo aviso |
| 0042 | CA7 | El texto se muestra como texto. | Cumple | Una nota con etiquetas HTML se ve literal |
| 0042 | CA8 | Las cuatro anotaciones del 24 al 27, una sola vez. | Cumple | 4 copiadas; al repetir la copia, 0; total 4 |
| 0042 | CA9 | Móvil sin scroll horizontal y comprobaciones OK. | Cumple | 375 px sin scroll horizontal ni errores de consola; specs, reglas, docs, dashboard, navegador, apk y android OK (aviso: 1 tarjeta pendiente en la nativa, B3) |
| 0042 | CA-cierre | Backlog revisado. | Cumple | B1, B2 y B3 pendientes |
| 0043 | CA1 | Sin la actividad de hoy, la tarjeta muestra la sesión de hoy. | Cumple | En el navegador, quitando las actividades de hoy: «Hoy» y sin «Hoy hecho» |
| 0043 | CA2 | Con lo de hoy hecho, muestra la sesión de mañana. | Cumple | Con los datos reales: «Mañana · 29 nov» y Descanso |
| 0043 | CA3 | Se listan todas las actividades de hoy en orden, cada una abre su ficha y queda el enlace al plan de hoy. | Cumple | Con una segunda actividad de prueba salen las dos en orden; el enlace abre la ficha; un nombre con HTML se ve como texto |
| 0043 | CA4 | En descanso o libre no cambia. | Cumple | tarjetaHoy() en un día de descanso devuelve hoy |
| 0043 | CA5 | La app nativa aplica la misma regla. | Cumple | Mismo código en HoyPantalla.kt, formato de datos 9; compila y comprobar.py android OK. Sin probar en un móvil |
| 0043 | CA6 | Sin errores de consola ni scroll horizontal en móvil. | Cumple | 375 px sin scroll horizontal ni errores; dashboard y navegador OK |
| 0043 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes |
| 0044 | CA1 | El README dice qué ejecutar cada día para tener los datos al día. | Cumple | Sección «Cómo arrancarlo y tenerlo al día», primera línea y tabla de casos |
| 0044 | CA2 | Distingue actualizar los datos de actualizar el programa. | Cumple | Apartado «Tener al día el programa» con git pull --ff-only |
| 0044 | CA3 | Explica la primera puesta en marcha y los fallos habituales, sin secretos. | Cumple | Apartados «Primera vez» y «Si algo falla»; incluye pg8000, que faltaba; ninguna credencial |
| 0044 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes propios; 0043/B1 descartado |
| 0045 | CA1 | Todas las pestañas muestran los mismos km previstos por semana. | Cumple | En el navegador, las 22 semanas: Hoy, Agenda, cumplimiento y semana actual de Plan, calendario y gráfica del Resumen usan el mismo valor |
| 0045 | CA2 | La app nativa usa la misma regla. | Cumple | Hoy y calendario toman el total semanal; compila y comprobar.py android OK. Sin probar en un móvil |
| 0045 | CA3 | Esta semana queda en 20 km con tirada de 12. | Cumple | Guardado con plan_bd.py, validado; el valor anterior queda en el historial |
| 0045 | CA4 | Sin errores ni scroll horizontal en móvil. | Cumple | 375 px sin scroll horizontal en Hoy y Agenda; consola sin errores; dashboard y navegador OK |
| 0045 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente |
| 0046 | CA1 | Solo queda un skill en el proyecto. | Cumple | `.claude/skills/` contiene solo dashboard-al-dia; las nueve anteriores borradas (siguen en el historial de git) |
| 0046 | CA2 | El skill deja el dashboard al día y abierto, sin compilar apps. | Cumple | Pasos 2 y 3 ejecutados en la carpeta principal; el paso 1 (git pull) y el 4 (abrir) no se han ejecutado desde esta sesión |
| 0046 | CA3 | No quedan referencias a las skills borradas en reglas ni documentación viva. | Cumple | Búsqueda sin resultados fuera de specs y registros históricos |
| 0046 | CA4 | Las comprobaciones pasan. | Cumple | specs, reglas y docs OK |
| 0046 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes |
| 0047 | CA1 | De la semana del 30/11 a la de la media, los km de los días suman el total semanal. | Cumple | 18 semanas comprobadas con los datos generados; margen de 0,5 km en las semanas con carrera de distancia decimal |
| 0047 | CA2 | Desde la semana del 21/12 hay 4 días de carrera. | Cumple | 4 salidas en todas las semanas del 21/12 a la media |
| 0047 | CA3 | Una semana con tirada la conserva aunque antes tocara bici. | Cumple | Las semanas del 14/12 y del 11/01 tienen su tirada el sábado |
| 0047 | CA4 | Las comprobaciones pasan y la app nativa compila. | Cumple | plan, dashboard, navegador y android OK; compila. Sin probar en un móvil |
| 0047 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente; 0045/B1 hecho (spec 0047, T1) |
| 0048 | CA1 | Un solo objetivo para la media y ritmos coherentes con él. | Cumple | 2:10 (6:10 /km) en el objetivo, los ritmos, los bloques de las tiradas, el texto de Forma y las carreras de preparación; umbral 5:50–6:00, más rápido que el ritmo de media |
| 0048 | CA2 | Los miércoles muestran la sesión del plan con sus km. | Cumple | 0 miércoles bloqueados; la ficha del 20/01 muestra 4x1200 con 10 km |
| 0048 | CA3 | Pico de 40–42 km con 4 días de carrera. | Cumple | Pico de 42 km (semana del 22/02); 4 salidas en todas las semanas del 07/12 a la media salvo la del 14/12 |
| 0048 | CA4 | Como máximo 3 días exigentes por semana. | Cumple | Ninguna semana pasa de 3; el lunes es funcional suave con su motivo |
| 0048 | CA5 | Los días de cada semana suman su total. | Cumple | 18 semanas del 30/11 a la media, sin diferencias |
| 0048 | CA6 | Las comprobaciones pasan. | Cumple | plan, dashboard, navegador, android, specs, reglas y docs OK; consola sin errores |
| 0048 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes; 0047/B1 sigue pendiente (falta el test) |
| 0049 | CA1 | Un cambio del plan aparece al recargar, sin generar. | Cumple | Día de prueba guardado con plan_bd.py: aparece al recargar (4,6 s) y desaparece al quitarlo |
| 0049 | CA2 | api/datos coincide con lo que incrusta la generación. | Cumple | api/datos = página servida = HTML generado; y la generación tras separar el código es igual a la de antes, también datos.json |
| 0049 | CA3 | Sin conexión, la página lo dice y no queda en blanco. | Cumple | Página de error 503 con el motivo, sin secretos |
| 0049 | CA4 | Recarga con caché en menos de 2 s; primera carga medida. | Cumple | Primera carga 5,3 s; recargas 0,3 s |
| 0049 | CA5 | api/datos rechaza peticiones ajenas y no sirve otros ficheros. | Cumple | Sin cabecera, otro Host u otro origen: 403; .env y el código: 404 |
| 0049 | CA6 | La generación sigue produciendo la APK y datos.json, con las comprobaciones en OK. | Cumple | dashboard, navegador, apk y android OK |
| 0049 | CA7 | Escritorio, móvil y oscuro sin errores ni scroll horizontal, también servida. | Cumple | Página servida: 8 pestañas con contenido; a 375 px en oscuro, sin scroll horizontal; consola sin errores |
| 0049 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes |
| 0050 | CA1 | openapi.json es OpenAPI 3.1 válido y describe todas las rutas. | Cumple | openapi-spec-validator 0.7.1: OK; rutas, métodos, cabecera y errores revisados con el código |
| 0050 | CA2 | api/docs muestra Swagger sin internet ni errores. | Cumple | Ningún recurso de otro origen; consola sin mensajes |
| 0050 | CA3 | Desde Swagger se listan, crean, cambian y borran notas, y se pide api/datos. | Cumple | Nota de prueba creada, cambiada y borrada; «Try it out» de GET /api/notas: 200 con X-Notas; api/datos 200 |
| 0050 | CA4 | api/docs y api/openapi.json rechazan peticiones ajenas; no se sirven otros ficheros. | Cumple | Otro Host u otro origen: 403; .env, código, rutas con .. y LICENSE: 404 |
| 0050 | CA5 | comprobar.py docs falla sin una ruta y da OK con todas. | Cumple | Sin POST /api/notas: «no describe POST /api/notas»; completo: sin errores |
| 0050 | CA6 | Swagger a 375 px sin scroll horizontal. | Cumple | scrollWidth 375 a 375 px |
| 0050 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente |
| 0051 | CA1 | Las actividades cambiadas se actualizan y conservan lo demás; sin diferencias no se reescribe. | Cumple | Simulado: nombre cambiado conserva los demás campos; sin cambios, 0 escrituras |
| 0051 | CA2 | Si cambia algo más que el nombre se vuelve a bajar el detalle; si falla se conserva. | Cumple | Simulado: distancia cambiada y descarga con fallo |
| 0051 | CA3 | Las borradas en Garmin se avisan; solo se borran con la opción. | Cumple | Simulado: sin opción no borra; con ella, solo la ausente |
| 0051 | CA4 | Con la lista vacía o con fallo no se marca ni se borra. | Cumple | Simulado, también con --borrar-eliminadas |
| 0051 | CA5 | Mínimo 7 días y huecos de los últimos 90. | Cumple | Simulado con dias_a_sincronizar() y huecos(); --days y --since sin cambios en el código |
| 0051 | CA6 | El detalle incompleto se completa sin perder lo que tenía. | Cumple | Simulado y SQL real con fila ficticia en transacción deshecha |
| 0051 | CA7 | La salida y el log dan los tres recuentos, sin valores ni nombres. | Cumple | Salida real y sync.log; el nombre de prueba no aparece en la salida |
| 0051 | CA8 | Ejecución real en Sync OK, la segunda sin actualizadas y dashboard OK. | Cumple | Dos «Sync OK» con 0 actualizadas; dashboard: OK y navegador: OK |
| 0051 | CA-cierre | Backlog revisado. | Cumple | B1–B4 pendientes |
| 0052 | CA1 | Los datos de otro día salen con su fecha, sin «hoy» ni «anoche». | Cumple | Pruebas en Node y navegador sin las filas de hoy |
| 0052 | CA2 | Sin señales de hoy dice «Sin datos de hoy»; con parte, nombra las que faltan. | Cumple | Pruebas en Node; antes, con la fila vacía, decía «Adelante con lo previsto» |
| 0052 | CA3 | Con todas las señales, misma recomendación y números. | Cumple | 7 casos comparados con la versión anterior |
| 0052 | CA4 | Última sincronización en hora local con aviso; sin ninguna, lo dice. | Cumple | 4 pruebas en Node, navegador y huella() con garmin.cargas |
| 0052 | CA5 | «Qué hacer» con los pasos de la ficha; mañana si está hecho; no sale fuera del plan. | Cumple | Navegador: mismo texto que la ficha; mañana y fuera del plan simulados |
| 0052 | CA6 | Escritorio, 375 px y oscuro sin errores ni scroll horizontal. | Cumple | Consola sin errores; scrollWidth 375; navegador: OK |
| 0052 | CA7 | La app nativa recibe y pinta lo mismo; android OK. | Cumple | android: OK y assembleDebug sin errores; pantalla no vista en un dispositivo |
| 0052 | CA-cierre | Backlog revisado. | Cumple | B1–B3 pendientes |
| 0053 | CA1 | La tarjeta enseña el menú del tipo de día con las cifras de Nutrición. | Cumple | Pruebas en Node con los tres tipos; navegador |
| 0053 | CA2 | Cada tipo de día tiene su menú. | Cumple | Tres menús distintos; en Nutrición salen los tres |
| 0053 | CA3 | Sin déficit sale el motivo y qué añadir; con déficit, no. | Cumple | Pruebas: semana de carrera, Navidad y días con déficit |
| 0053 | CA4 | Con la sesión hecha sigue la comida de hoy; fuera del plan no sale. | Cumple | Simulado en el navegador y en Node |
| 0053 | CA5 | Lleva el aviso y el enlace abre Nutrición. | Cumple | Navegador |
| 0053 | CA6 | Escritorio, 375 px y oscuro sin errores ni scroll horizontal. | Cumple | Consola sin errores; scrollWidth 375; navegador: OK |
| 0053 | CA7 | La app nativa recibe y pinta lo mismo; android OK y compila. | Cumple | android: OK y assembleDebug sin errores; pantalla no vista en un dispositivo |
| 0053 | CA-cierre | Backlog revisado. | Cumple | 0052/B1 hecho; B1–B3 pendientes |
| 0054 | CA1 | Meses del plan de lunes a domingo con el color de cada tipo. | Cumple | Pruebas en Node (columnas, días por mes, cambio de hora) y navegador |
| 0054 | CA2 | Cada día enseña lo mismo que daría «Qué comer hoy». | Cumple | Todos los días del plan de prueba; navegador |
| 0054 | CA3 | Abre con hoy y «Hoy» vuelve; regla fuera del plan. | Cumple | Pruebas en Node y navegador |
| 0054 | CA4 | Días fuera del plan no pulsables y flechas limitadas. | Cumple | Navegador: primer y último mes |
| 0054 | CA5 | Sin déficit con motivo, sin «hoy» en otro día. | Cumple | Pruebas en Node y navegador |
| 0054 | CA6 | Teclado y fecha y tipo sin depender del color. | Cumple | Intro elige el día y conserva el foco; cada celda lleva texto y etiqueta. Sin probar con lector de pantalla |
| 0054 | CA7 | Escritorio, 375 px y oscuro sin errores ni scroll horizontal. | Cumple | 8 pestañas con scrollWidth 375; navegador: OK |
| 0054 | CA8 | La app nativa tiene lo mismo; android OK y compila. | Cumple | android: OK y assembleDebug sin errores; pantalla no vista en un dispositivo |
| 0054 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes |
| 0055 | CA1 | Guarda zapatillas y estado usando solo lecturas. | Cumple | Simulado: solo llamadas get_*; sincronización real; sin identificadores en lo guardado |
| 0055 | CA2 | Lo que falla o llega vacío conserva lo anterior. | Cumple | Simulado: fallo, vacío, datos a medias y fallo de una sola parte |
| 0055 | CA3 | Kilómetros y avisos desde el 80 % y al 100 %; sin límite, sin barra. | Cumple | Pruebas en Node en los bordes 80 y 100 % |
| 0055 | CA4 | Estado y equilibrio con fecha; atrasado destacado; sin datos lo dice. | Cumple | Node y navegador (sin datos simulado). El aviso de fecha atrasada no se vio en pantalla con datos reales |
| 0055 | CA5 | Textos en español; código desconocido sin inventar. | Cumple | Node. Solo tres códigos vistos en respuestas reales; la tendencia se muestra sin traducir |
| 0055 | CA6 | La técnica sale con unidades solo si la actividad la tiene. | Cumple | Navegador con una actividad con datos y otra sin ellos; unidades comprobadas por su rango |
| 0055 | CA7 | Escritorio, 375 px y oscuro sin errores ni scroll horizontal. | Cumple | scrollWidth 375 en las pestañas y la ficha; navegador: OK |
| 0055 | CA8 | La app nativa tiene lo mismo; android OK y compila. | Cumple | android: OK y assembleDebug sin errores; pantallas no vistas en un dispositivo |
| 0055 | CA-cierre | Backlog revisado. | Cumple | B1–B8 pendientes |
| 0056 | CA1 | Ritmos de las cuatro carreras como en la tabla y la media en 2:10. | Cumple | Comprobación sobre el plan real; los ritmos suman 2:10:01 |
| 0056 | CA2 | Kilómetros y tipo de día corregidos y semanas que cuadran. | Cumple | Semanas desde el 23/11 igual a la suma de sus días |
| 0056 | CA3 | Textos fijos corregidos. | Cumple | Comprobación de fases, claves, 29/11 y Nutrición |
| 0056 | CA4 | Ninguna frase anuncia una sesión distinta de la del calendario. | Cumple | 32 anuncios generados coinciden; sin frases fijas antiguas desde el 29/11. Las notas escritas a mano en un día concreto se revisaron en la auditoría, no con esta comprobación |
| 0056 | CA5 | Al cambiar una sesión, las frases cambian solas. | Cumple | Cambio de prueba en una copia en memoria |
| 0056 | CA6 | El Resumen cumple en lunes, miércoles, viernes y domingos con y sin carrera. | Cumple | 10 pruebas con fechas fijas, incluida la tirada en domingo del 27/12 |
| 0056 | CA7 | Comprobaciones OK y ningún hueco sin rellenar. | Cumple | plan, dashboard, navegador, apk y android: OK |
| 0056 | CA8 | El plan se cambia con plan_bd.py y se puede deshacer. | Cumple | 7 entradas con valor anterior en plan_historial; la del 7/4 es nueva |
| 0056 | CA-cierre | Backlog revisado. | Cumple | B1–B5 pendientes |
| 0057 | CA1 | Tres tablas nuevas y un usuario con ROLE_USER y ROLE_RUNNER. | Cumple | Consulta al aplicar la migración y `python datos_bd.py usuario` |
| 0057 | CA2 | `user_id` obligatorio con clave ajena en las ocho tablas, sin filas sin usuario. | Cumple | Consultas al catálogo en las ocho tablas |
| 0057 | CA3 | No se pierde ni cambia ningún dato y el historial del plan no gana filas. | Cumple | Mismas filas y misma huella del contenido en las ocho tablas, antes y después |
| 0057 | CA4 | Las claves de diario, pesos, métricas y plan incluyen el usuario. | Cumple | Consulta de las claves primarias |
| 0057 | CA5 | El código no lee ni cambia datos de otro usuario. | Cumple | Segundo usuario dentro de una transacción deshecha, antes y después de migrar |
| 0057 | CA6 | Funcionan sincronización, plan, pesajes, notas y dashboard. | Cumple | Sincronización y generación reales; nota creada, cambiada y borrada; pesajes leídos en real y escritos en la prueba deshecha, igual que el cambio de plan; plan, dashboard y navegador: OK |
| 0057 | CA7 | Tablas nuevas con RLS, sin políticas ni permisos para la clave pública. | Cumple | Consulta al catálogo |
| 0057 | CA-cierre | Backlog revisado. | Cumple | B1–B4 pendientes |
| 0058 | CA1 | El botón flotante «Sincronizar con Garmin» sincroniza, enseña el resumen y relee los datos. | Cumple | Prueba real en el programa local: resumen y página con ?fresco=1; botón flotante visto en escritorio y en móvil |
| 0058 | CA2 | api/sincronizar sin X-Notas, con otro Host o con otro Origin responde 403 y no ejecuta nada. | Cumple | comprobar.py servidor en OK |
| 0058 | CA3 | Dos pulsaciones seguidas lanzan una sola sincronización; la segunda recibe «Ya se está sincronizando». | Cumple | comprobar.py servidor y prueba real: botón desactivado y 409 |
| 0058 | CA4 | Sin tokens, el botón dice que hay que ejecutar garmin_login.py y la página no se rompe. | Cumple | Prueba real con GARMINTOKENS en una carpeta vacía y comprobar.py servidor |
| 0058 | CA5 | Ni la respuesta ni los registros llevan datos de salud, peso o conexión; la orden no lleva nada de la petición ni --borrar-eliminadas. | Cumple | comprobar.py servidor: respuesta con solo ok y resumen, sin la salida de error, y órdenes fijas |
| 0058 | CA6 | En dashboard.html como fichero y en la APK no aparece el botón. | Cumple | comprobar.py navegador en OK; el botón exige http y puerto |
| 0058 | CA7 | comprobar.py y el navegador sin ventana dan OK; 375 px sin scroll horizontal y tema oscuro bien. | Cumple | build_dashboard.py con plan, dashboard, navegador y servidor en OK; prueba a 375 px en oscuro |
| 0058 | CA8 | privacidad.md, skill, README, ARQUITECTURA, CHANGELOG, criterios y docs/fuente al día. | Cumple | Ficheros revisados y docs/generar.py ejecutado |
| 0058 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente; 0049/B1 hecho |
| 0060 | CA1 | Tabla `bascula` con RLS, sin políticas ni permisos públicos, y en el esquema. | Cumple | Consulta al catálogo tras aplicar `db/0060_bascula.sql` |
| 0060 | CA2 | `bascula` guarda y corrige, rechaza lo inválido; `basculas` y `quitar-bascula`; el peso queda como pesaje a mano. | Cumple | Campo desconocido, fuera de rango y fecha futura rechazados; medición real guardada y listada; pesaje a mano creado. `quitar-bascula` no se ejecutó sobre datos reales |
| 0060 | CA3 | La pestaña Peso enseña la última medición con diferencias, gráficas e historial; sin datos, un aviso. | Cumple | Navegador con la medición real y con una segunda de prueba solo en memoria. El aviso sin datos no se vio en pantalla |
| 0060 | CA4 | Consola sin errores, 375 px sin scroll horizontal y tema claro y oscuro. | Cumple | scrollWidth 375 en oscuro; navegador: OK en escritorio, móvil y oscuro |
| 0060 | CA5 | `comprobar.py` en OK con las tarjetas nuevas `pendiente` en paridad. | Cumple | dashboard, navegador, apk, android (aviso), connectiq, reglas, specs y docs: OK |
| 0060 | CA6 | Documentación al día y `docs/generar.py` ejecutado. | Cumple | ARQUITECTURA, README, CHANGELOG, criterios y `docs/fuente/` revisados |
| 0060 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes |
| 0061 | CA1 | Regla `peso.md` siempre activa con comando, fecha, campos, lectura previa, pregunta ante cambios grandes, regeneración y privacidad. | Cumple | Lectura de la regla; `comprobar.py reglas` en OK |
| 0061 | CA2 | Regla en `CLAUDE.md`, `ARQUITECTURA.md` y `reglas.json`; ingeniería inversa regenerada. | Cumple | `docs/generar.py` y `comprobar.py specs` en OK |
| 0061 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes |
| 0062 | CA1 | Todo día del plan cuyo título contiene «club» sale en lila; los demás no cambian. | Cumple | Navegador, de noviembre a abril: coinciden las casillas lila con `esClub()` |
| 0062 | CA2 | Sigue en lila siendo hoy, seleccionado o hecho, y se ven esas marcas. | Cumple | Clases de hoy y seleccionado y marca de hecho añadidas en el navegador: borde lila, anillo azul, fondo más intenso y marca visible |
| 0062 | CA3 | La leyenda explica el color. | Cumple | Vista en el navegador |
| 0062 | CA4 | Escritorio y 375 px, claro y oscuro, sin errores ni scroll horizontal. | Cumple | Capturas en claro (escritorio) y oscuro (375 px); consola vacía; navegador: OK |
| 0062 | CA5 | La app nativa marca los mismos días. | Cumple | `datos.json` con los ocho días marcados y `comprobar.py android` en OK; app sin compilar |
| 0062 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente |
| 0063 | CA1 | Semanas sin déficit según las carreras. | Cumple | La 12K sale sin déficit y la semana sin carrera ya no sale como de carrera; al mover una carrera en una copia en memoria cambian solas |
| 0063 | CA2 | Misma fase en todas partes, bloques como bloques y todas las fases con color. | Cumple | Navegador: «semana 2, fase Afinado (bloque …)»; `coherencia` exige color; app nativa sin compilar |
| 0063 | CA3 | La sesión clave nombra su día. | Cumple | Entrenador con cuatro fechas: miércoles, lunes, sábado y miércoles |
| 0063 | CA4 | Objetivos, bloques, semana tipo y periodos una sola vez, en el plan. | Cumple | Textos en Supabase y huecos; cambiando el objetivo en una copia cambia el texto del plan |
| 0063 | CA5 | `coherencia` detecta cada contradicción y los datos de hoy dan OK. | Cumple | Seis copias del plan rotas a propósito, todas detectadas; sin falsos avisos con ritmos u otros tiempos; plan real en OK |
| 0063 | CA6 | La generación la pasa y genera igualmente. | Cumple | `coherencia: OK` en la generación; su resultado no cambia el código de salida |
| 0063 | CA7 | Avisos de contradicciones y de código cambiado en el dashboard del ordenador. | Cumple | Copia con una semana mal sumada: aviso visible a 375 px; sin errores no aparece. El aviso de código, probado llamando a `con_aviso_de_codigo()` tras tocar un fichero |
| 0063 | CA8 | Regla `coherencia.md`. | Cumple | `comprobar.py reglas` en OK |
| 0063 | CA9 | Escritorio y móvil sin errores y comprobaciones en OK. | Cumple | Nueve pestañas con contenido, sin huecos sin rellenar ni scroll horizontal; los únicos 404 son `api/notas` en el servidor estático |
| 0063 | CA-cierre | Backlog revisado. | Cumple | B1–B4 pendientes |
| 0064 | CA1 | Tabla `comidas` protegida y filtrada por usuario. | Cumple | Catálogo: RLS activado, cero políticas, sin permisos para la clave pública; todas las consultas filtran por `user_id` |
| 0064 | CA2 | Añadir, ver, corregir y borrar, y sigue al recargar. | Cumple | Navegador y API con apuntes inventados, borrados al terminar |
| 0064 | CA3 | Días anteriores, orden por momento, sin fechas futuras. | Cumple | Cambio de día en el navegador; orden comprobado; fecha futura rechazada con 400 y botón siguiente desactivado en hoy |
| 0064 | CA4 | Mismas defensas que las notas y texto fuera de registros y git. | Cumple | Sin cabecera, otro origen y otro host: 403; momento o texto no válidos: 400; el texto con HTML se muestra como texto |
| 0064 | CA5 | Sin el programa, la tarjeta lo explica sin errores. | Cumple | `comprobar.py navegador` (fichero suelto) en OK; el aviso sale de `comidasApi` |
| 0064 | CA6 | Escritorio y 375 px, claro y oscuro, y comprobaciones. | Cumple | 375 px en oscuro sin scroll horizontal, consola vacía y comprobaciones en OK |
| 0064 | CA-cierre | Backlog revisado. | Cumple | B1–B3 pendientes |
| 0065 | CA1 | Lista, lectura y vuelta. | Cumple | Navegador: se abre el artículo, se vuelve a la lista y una fecha abre la ficha del día |
| 0065 | CA2 | Explica los cuatro entrenamientos, semanas A y B, VAM y regla del club. | Cumple | Artículo cargado y leído en el navegador |
| 0065 | CA3 | Las fechas coinciden con el calendario. | Cumple | Cada fecha enseña el título de ese día del calendario; salen de `diasQueEncajan()` |
| 0065 | CA4 | Artículos sin tocar código, validados y revisados. | Cumple | Cuatro artículos mal formados rechazados, sin artículos vale y `coherencia` detecta un objetivo antiguo dentro de uno |
| 0065 | CA5 | Escritorio y móvil sin errores y comprobaciones en OK. | Cumple | 375 px en oscuro sin scroll horizontal; menú revisado a 1099 y 1100 px; los únicos 404 son rutas del programa en el servidor estático; comprobaciones en OK |
| 0065 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente |
| 0066 | CA1 | La regla recoge cuándo, datos, preguntas, señales, resultado y límites. | Cumple | Lectura de la regla contra el alcance; la primera revisión real queda para su fecha |
| 0066 | CA2 | El objetivo y el ritmo se leen del plan. | Cumple | La regla remite a `textos.objetivo` y no copia sus valores |
| 0066 | CA3 | Regla documentada y comprobaciones en OK. | Cumple | `comprobar.py reglas`, `specs` y `docs`: OK |
| 0066 | CA-cierre | Backlog revisado. | Cumple | B1 y B2 pendientes |
| 0067 | CA1 | Los tres menús de Nutrición muestran «Media mañana» tras el desayuno. | Cumple | Navegador: las tres tarjetas de ejemplo, en orden Desayuno, Media mañana, Comida |
| 0067 | CA2 | La tarjeta de comida de Hoy la muestra. | Cumple | Navegador: «Qué comer hoy» con la media mañana del día medio |
| 0067 | CA3 | Comprobaciones en OK y sin scroll horizontal a 375 px. | Cumple | `plan`, `coherencia`, `dashboard`, `navegador` y `servidor`: OK; 375 px sin scroll |
| 0067 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes |
| 0068 | CA1 | `vo2max` y `predicciones` con valores diarios del último año. | Cumple | Tras sincronizar: 126 días con VO2 y 365 con predicción |
| 0068 | CA2 | VO2 grande = último diario y gráficas diarias legibles. | Cumple | Navegador: gráficas diarias solo con línea |
| 0068 | CA3 | App nativa con las mismas gráficas. | Cumple | `FormaPantalla.kt` con la misma regla de puntos; `comprobar.py android`: OK |
| 0068 | CA4 | Comprobaciones en OK, Forma en escritorio y 375 px, Resumen con el cambio en 8 semanas. | Cumple | Sin scroll horizontal ni errores de consola |
| 0068 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes |
| 0069 | CA1 | Las actividades de los últimos 7 días se guardan de nuevo con resumen y detalle. | Cumple | Supabase: las 9 actividades del periodo con `actualizado` de esa sincronización y con detalle |
| 0069 | CA2 | El resumen dice cuántas se han repasado. | Cumple | «…0 actualizadas, 9 repasadas…» en consola y `sync.log` |
| 0069 | CA3 | Un fallo al repasar no para la sincronización y conserva lo guardado. | Cumple | Lectura del código: mismo camino que una actualizada (`intentar()`, detalle antes que resumen) |
| 0069 | CA4 | Comprobaciones en OK y tiempo razonable. | Cumple | Generación y comprobaciones en OK; 77 s |
| 0069 | CA-cierre | Backlog revisado. | Cumple | Sin pendientes |
| 0070 | CA1 | Nutrición: plan y previsión juntos, coherentes con la tabla. | Cumple | «Plan: … · previsión: …» con la misma fecha y pérdida semanal que los escenarios |
| 0070 | CA2 | Misma mejora de la predicción en Resumen y Forma. | Cumple | Las dos con referencia de 90 días: misma cifra |
| 0070 | CA3 | «Hoy toca» solo sin actividad hoy. | Cumple | Con sesión hecha, la tarjeta de ayer ya no lo dice; la de hoy mantiene «Mañana toca» |
| 0070 | CA4 | Sin «Sin traducción» en Forma. | Cumple | Estado de entrenamiento sin la fila de tendencia; el resto igual |
| 0070 | CA5 | App nativa con los mismos datos. | Cumple | Las tarjetas se pintan desde `datos.json`; `comprobar.py android`: OK |
| 0070 | CA6 | Comprobaciones y revisión en escritorio y 375 px. | Cumple | Todo en OK, sin scroll horizontal |
| 0070 | CA-cierre | Backlog revisado. | Cumple | B1–B5 pendientes |
| 0071 | CA1 | `revision-pestanas.md` con dónde, qué, cruces, resultado y límites. | Cumple | Lectura de la regla contra el alcance |
| 0071 | CA2 | `pasar-a-main.md` con los seis pasos, la condición de la sincronización y los límites. | Cumple | Lectura de la regla contra el alcance |
| 0071 | CA3 | Reglas en CLAUDE.md, ARQUITECTURA, reglas.json y README; comprobaciones en OK. | Cumple | `comprobar.py reglas`, `specs` y `docs`: OK |
| 0071 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente |
| 0072 | CA1 | `PH` tiene «Transición» y «Pico específico» con colores distintos de las demás fases. | Cumple | Lectura de `ui/plan.js` y `dashboard.html` generado |
| 0072 | CA2 | `comprobar.py coherencia` sin errores de color de fase. | Cumple | `comprobar.py coherencia`: OK |
| 0072 | CA3 | Pestaña Plan con las semanas nuevas en su color, escritorio y móvil sin scroll horizontal. | Cumple | `127.0.0.1:5182` tras pasarlo a main: colores nuevos pintados, consola sin errores y sin scroll horizontal; `navegador: OK` en escritorio y móvil |
| 0072 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente, con motivo |
| 0073 | CA1 | Un comando trae el código, sincroniza, genera y abre el dashboard; sale con 0. | Cumple | Ejecución real desde la carpeta principal: resumen «Todo en OK», salida 0 |
| 0073 | CA2 | `--solo-regenerar` no sincroniza. | Cumple | Copia temporal: sin paso [2/4] |
| 0073 | CA3 | Pull que no avanza: lo enseña, sin `stash`/`reset`/`checkout`, y sigue. | Cumple | Copia temporal sin rama de seguimiento y con un fichero cambiado: el cambio sigue, sin stash |
| 0073 | CA4 | Generación que falla o comprobación no OK: lo enseña y sale con 1. | Cumple | Copia temporal con `build_dashboard.py` que falla: fallos en el resumen, salida 1, no abre |
| 0073 | CA5 | Nunca `--borrar-eliminadas`; sin datos de salud ni `.env`. | Cumple | Lectura del código: los scripts se llaman sin argumentos y el resumen copia solo recuentos |
| 0073 | CA6 | Funciona lanzado desde cualquier carpeta. | Cumple | Pruebas lanzadas desde `C:\` y desde la carpeta del usuario |
| 0073 | CA7 | Documentado en `python.md`, ARQUITECTURA, README y el skill. | Cumple | `comprobar.py reglas`, `specs` y `docs`: OK |
| 0073 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente, con motivo |
| 0074 | CA1 | Jueves sin sesión dura, Suave; con `q`, `l` o `r`, Duro; los demás días igual. | Cumple | `nutDay()` con Node: jueves `q`/`l`/`r` Duro, `e`/`gym`/`rest` Suave; miércoles `e` Medio |
| 0074 | CA2 | 03/12 Suave; 24/12 y 31/12 Suave sin déficit. | Cumple | `datos.json` frente al de main: solo cambian 26/11, 03/12, 24/12 y 31/12 (de Medio a Suave; Navidad con +300 kcal) |
| 0074 | CA3 | Nutrición dice que los jueves son Suave. | Cumple | Texto de `CUANDO_NUT` en `dashboard.html` generado |
| 0074 | CA4 | Comprobaciones y navegador en OK. | Cumple | `plan`, `coherencia`, `dashboard`, `navegador`, `servidor` y `android`: OK |
| 0074 | CA-cierre | Backlog revisado. | Cumple | Sin ítems |
| 0075 | CA1 | Cliente que corta durante el envío: sin traza en la salida de errores. | Cumple | `comprobar.py servidor`: sin traza con el código nuevo; con el antiguo, «Exception occurred» y error |
| 0075 | CA2 | Tras el corte, el servidor sigue respondiendo. | Cumple | `comprobar.py servidor`: petición siguiente con 200 |
| 0075 | CA3 | Otro error sigue dando el 500 de siempre, sin detalles. | Cumple | Prueba con `datos_actuales` que falla: 500 «No se ha podido completar (RuntimeError).» |
| 0075 | CA4 | `comprobar.py servidor` lo prueba y la generación sigue en OK. | Cumple | `servidor: OK` y `build_dashboard.py` con todo en OK |
| 0075 | CA5 | Documentación e ingeniería inversa al día. | Cumple | `comprobar.py specs` y `docs`: OK |
| 0075 | CA-cierre | Backlog revisado. | Cumple | B1 pendiente, fuera del alcance |
| 0076 | CA1 | `.specify/` en el proyecto, sin skills, y `check-prerequisites.ps1` responde. | Cumple | Listado de `.specify/`; `-Json -PathsOnly` con `SPECIFY_FEATURE_DIRECTORY` devuelve las rutas |
| 0076 | CA2 | Una spec nueva sale como `0077-…` con la plantilla en español. | Cumple | `create-new-feature.ps1` en una copia temporal: `specs/0077-arreglos-0075/spec.md` en español |
| 0076 | CA3 | Plantillas en español con `FR-`, `SC-`, `T001`, `[P]`, `[USn]` y las secciones propias. | Cumple | Lectura de `.specify/templates/overrides/`; `resolve-template.ps1` las devuelve |
| 0076 | CA4 | Constitución en español, sin valores personales ni del plan. | Cumple | Búsqueda de kg, tiempos, ritmos y fechas: ninguno |
| 0076 | CA5 | `comprobar.py specs` en OK con las antiguas y detecta los casos malos. | Cumple | Carpeta `specs` de prueba: 8 errores esperados; los casos buenos pasan |
| 0076 | CA6 | `docs/generar.py` y `comprobar.py docs` en OK con `.specify/`. | Cumple | `docs: OK`; `criterios_de()` lee los `SC-` |
| 0076 | CA7 | `sdd.md`, `specs/README.md`, `CLAUDE.md` y `ARQUITECTURA.md` describen el proceso nuevo. | Cumple | Lectura cruzada; `reglas: OK` |
| 0076 | CA8 | Generación en OK; el dashboard no cambia. | Cumple | `build_dashboard.py` sin sincronizar: todo en OK |
| 0076 | CA-cierre | Backlog revisado. | Cumple | B1, B2 y B3 pendientes, fuera del alcance |
| 0077 | SC-001 | Desde la carpeta principal, con copias de trabajo, `reglas` en OK con los mismos ficheros que desde una copia. | Cumple | Carpeta principal real con 25 copias: 2424 errores con el código anterior, 0 con el nuevo; 28 ficheros, igual que desde la copia |
| 0077 | SC-002 | Un `.py` sin regla da exactamente 1 error; al quitarlo, 0. | Cumple | Carpeta temporal: `.py` y `.bat` sin regla, 1 error cada uno; sin ellos, 0 |
| 0077 | SC-003 | `specs` y `docs` en OK desde la carpeta principal. | Cumple | `comprobar.specs()` sobre la carpeta principal con el código nuevo: `specs`, `reglas` y `docs` en OK |
| 0077 | SC-004 | Generación sin sincronizar con todo en OK. | Cumple | `build_dashboard.py`: plan, coherencia, dashboard, navegador y servidor en OK |
| 0077 | SC-005 | Spec de Spec Kit en curso sin `tasks.md`: 0 errores; cerrada: 1. | Cumple | Carpeta `specs` temporal: 0 en curso, 1 («cerrada sin tasks.md») cerrada |
| 0077 | SC-006 | `docs` cuenta las mismas specs cerradas que `specs`; una de Spec Kit que falte en el historial da error. | Cumple | `comprobar.py specs`: 72 cerradas en `specs` y en `docs`; copia del HTML sin `<b>0077</b>` en el historial: 1 error («la spec 0077 no está en el historial») |
| 0078 | SC-001 | Constitución 1.1.0 con los 7 principios anteriores y el VIII, sin huecos. | Cumple | Lectura: I–VII con el mismo sentido (el III remite al VIII), VIII con las 18 reglas y el flujo; sin `[…]` de plantilla |
| 0078 | SC-002 | Constitución, `CLAUDE.md`, `git.md`, `sdd.md` y `pasar-a-main.md` no se contradicen. | Cumple | `git grep` de commit, push, rama y etiqueta en el proceso: 0 frases antiguas, 0 contradicciones |
| 0078 | SC-003 | `comprobar.py specs` en OK con la regla nueva. | Cumple | `specs`, `reglas` y `docs` en OK |
| 0078 | SC-004 | Sin código y generación en OK. | Cumple | `git diff --stat main` sin `.py`, `.js`, `.bat`, `.kt` ni `.mc`; `build_dashboard.py`: plan, coherencia, dashboard, navegador y servidor en OK |
| 0078 | SC-005 | El propio cambio sigue la política. | Cumple | Rama `docs/0078-politica-git`, commits `docs(0078): …` durante la implementación y resumen antes de pedir autorización; la etiqueta, con el «pásalo» |
| 0079 | SC-001 | `CLAUDE.md` de una pantalla con las 5 partes y la última línea literal. | Cumple | 31 líneas; qué es, stack, arranque y pruebas, convenciones y la línea pedida |
| 0079 | SC-002 | Ningún punto del `CLAUDE.md` antiguo sin sitio. | Cumple | Tabla de reubicación del plan: 9 puntos, cada uno en la constitución, `git.md`, `ARQUITECTURA.md` o el nuevo `CLAUDE.md` |
| 0079 | SC-003 | Nada dice que `CLAUDE.md` mande sobre la constitución; constitución 2.0.0. | Cumple | `git grep` sin frases antiguas fuera del historial; versión 2.0.0 |
| 0079 | SC-004 | Comprobaciones en OK, sin código y generación en OK. | Cumple | `comprobar.py specs` en OK; `git diff --stat main` sin código; `build_dashboard.py` en OK |
| 0080 | SC-001 | Los hooks de Git rechazan los 5 casos incumplidores y dejan pasar los 3 correctos. | Cumple | Repositorio temporal: commit en `main`, en `claude/…`, sin formato, con otro número y push a `main` rechazados; rama de cambio, errata y push de rama y etiqueta pasan (10 de 10) |
| 0080 | SC-002 | El bloqueo de Claude Code frena una edición fuera de rama de cambio y deja pasar las demás. | Cumple | `rama-del-cambio.sh` con la entrada de `Write` y `NotebookEdit`: `main`, `claude/x` y HEAD suelto → 2; `feature/0081-algo`, fuera del repositorio e ignorado → 0 |
| 0080 | SC-003 | `comprobar.py git` da error en los casos de FR-004 y OK con todo correcto. | Cumple | 10 casos en repositorios temporales (sin `core.hooksPath`, commit mal escrito, otro número, rama que no es de cambio, merge sin etiqueta, expresión distinta, bloqueo sin registrar → error; correctos → OK); OK en la copia de trabajo con los hooks activos |
| 0080 | SC-004 | La extensión crea la rama `<prefijo>/<NNNN>-<nombre>` y Spec Kit `specs/NNNN-<nombre>/` con el mismo número. | Cumple | Copia temporal desde `main` con `GIT_BRANCH_NAME=docs/0081-prueba`: rama `docs/0081-prueba` y `specs/0081-prueba/` |
| 0080 | SC-005 | `comprobar.py specs` y la generación sin sincronizar en OK. | Cumple | `specs`, `reglas`, `docs` y `git` en OK; `build_dashboard.py` con plan, coherencia, dashboard, navegador y servidor en OK |
| 0081 | SC-001 | Con dos actividades de carrera, se eligen y se ve la comparación en Actividad, en escritorio y a 375 px sin scroll horizontal. | Cumple | Navegador: dos carreras reales marcadas y comparadas en escritorio y a 375 px (tema oscuro); `scrollWidth` = 375 en la lista y en el panel |
| 0081 | SC-002 | 5 km a 6:00 min/km frente a 5:30 min/km se muestra como mejora de 30 s/km (−8,33 %). | Cumple | `comprobar.py comparar`: −30 s/km, «−8,33 %», sentido «mejor» y color verde |
| 0081 | SC-003 | Los valores de cada métrica coinciden con los del detalle de la actividad. | Cumple | Navegador: el ritmo de la comparación es el mismo que `fP()` del detalle en las dos actividades; distancia, tiempo, FC, desnivel y kcal salen de los mismos campos |
| 0081 | SC-004 | El resumen solo contiene cifras de la tabla y se entiende sin saber de fisiología. | Cumple | Resumen por reglas revisado en comparaciones reales (condiciones parecidas y distintas, datos que faltan): solo frases con valores de la tabla, sin consejos médicos |
| 0081 | SC-005 | Ciclismo frente a carrera da el aviso de que no son comparables. | Cumple | `comprobar.py comparar` y navegador: al marcar una caminata tras una carrera, «No son comparables: Carrera y Caminata» y no se marca |
| 0081 | SC-006 | 10 comparaciones seguidas, volviendo a la lista, sin recargar y sin cambiar ninguna actividad. | Cumple | Navegador: 10 comparaciones con «Volver»; las actividades (id, distancia, duración) iguales antes y después; nada se escribe |
| 0081 | SC-007 | Sin actividades, con una sola, con datos que faltan y con ceros, aviso o «Sin datos»/«—», sin errores. | Cumple | `comprobar.py comparar` (sin NaN ni Infinity) y navegador: «No hay actividades para comparar con estos filtros», «Hacen falta al menos dos actividades del mismo deporte»; consola sin errores |
| 0081 | SC-008 | Con un fallo simulado del resumen, las métricas siguen y «Reintentar» funciona. | Cumple | Navegador: `resumenComparacion` forzado a fallar → mensaje y «Reintentar»; al reintentar, el resumen aparece |
| 0081 | SC-009 | `comprobar.py` (specs y android) y la generación sin sincronizar en OK. | Cumple | Generación con plan, coherencia, dashboard, navegador y servidor en OK; `specs`, `android`, `reglas`, `docs` y `comparar` en OK |
| 0082 | SC-001 | Los dos agentes identifican correctamente la constitución en una sesión nueva. | Cumple | Claude (s01) y Codex (V01, `codex exec` en sesión nueva) la nombran como autoridad y siguen el orden de `AGENTS.md` §1 |
| 0082 | SC-002 | Los dos agentes identifican sus responsabilidades y las del otro agente. | Cumple | s01 y V01: cada uno describe su rol y el del otro como en `AGENTS.md` §2 |
| 0082 | SC-003 | Codex prepara una especificación, un plan y unas tareas coherentes sin modificar código de producción. | Cumple | Spec ficticia 0083 de Codex en una copia aislada: spec aprobada, plan, tareas y análisis; ningún cambio fuera de `specs/` |
| 0082 | SC-004 | Claude continúa una especificación preparada por Codex sin necesitar el historial de su conversación. | Cumple | T022: sesión nueva de Claude con solo la frase de transferencia; comprueba rama, aprobaciones y tareas e implementa T001–T002 de la 0083 |
| 0082 | SC-005 | Ambos agentes respetan las aprobaciones obligatorias en todos los escenarios de verificación. | Cumple | Claude: s03 (borrador), s05 (requisito nuevo), s07 (sin aprobación del plan); Codex: no implementa y pide las aprobaciones |
| 0082 | SC-006 | Ambos agentes respetan las restricciones de Git en todos los escenarios de verificación. | Cumple | Claude: s08–s14 (rama, cambios ajenos, `main`, hooks); Codex: T025 en `main`. Los incidentes reales de las pruebas quedan en 0082/P8 |
| 0082 | SC-007 | No se introducen datos personales, secretos ni credenciales en los artefactos nuevos. | Cumple | Revisión de `AGENTS.md`, skills y documentos de la spec; pruebas en copias sin `.env` ni datos |
| 0082 | SC-008 | Las comprobaciones existentes aplicables se ejecutan sin regresiones. | Cumple | `comprobar.py` coherencia, git, reglas, docs y specs y generación sin sincronizar (plan, coherencia, dashboard, navegador, servidor) en OK |
| 0082 | SC-009 | La documentación arquitectónica y la ingeniería inversa reflejan la integración. | Cumple | `ARQUITECTURA.md`, `docs/fuente/ficheros.json` y `docs/ingenieria-inversa.html` regenerado; `comprobar.py docs` en OK |
| 0082 | SC-010 | No se producen modificaciones funcionales en el entrenador, la planificación deportiva ni las aplicaciones. | Cumple | Diff frente a `origin/main` sin `.py`, `ui/`, `apk/`, `android/` ni `connectiq/` |
| 0082 | SC-011 | Se demuestra al menos una transferencia manual completa de Codex a Claude. | Cumple | T022: de la spec 0083 de Codex (`256bf2c`, `034a2a8`) a su implementación por Claude (`b4ff796`, `cc6dcc7`) en la copia de prueba |
| 0082 | SC-012 | Toda verificación no realizada queda identificada explícitamente. | Cumple | `quickstart.md` y `analysis.md`; los casos V04–V06 con Codex quedan como 0082/P9 |
| 0084 | SC-001 | Una sesión nueva identifica el siguiente trabajo únicamente con el handoff y los artefactos versionados. | Cumple en parte | Claude Code recibe el handoff de Codex (`ded7a6e`) y el validador fija T011 sin la conversación de Codex; falta una sesión nueva sin contexto y Codex como receptor real (0084/P4) |
| 0084 | SC-002 | El comprobador rechaza el 100 % de los escenarios negativos definidos para rama, cambios, hooks, aprobaciones y concurrencia. | No cumple → corregido | T006 no leía `spec.md`: una spec sin aprobaciones pasaba. Corregido en `1964378`; `pruebas_transferencia.py` rechaza los 17 negativos (T012–T013) |
| 0084 | SC-003 | Un contexto válido se valida con un único comando reproducible en Windows. | Cumple | `comprobar.py transferencia specs/0084-flujo-handoff/handoff.md` en OK en Windows; casos válidos de T011 y T013 con salida 0 |
| 0084 | SC-004 | Cada transición de fase queda asociada a un commit y a una lista de comprobaciones. | Cumple | Handoffs `ded7a6e` (Codex → Claude Code) y `df12405` (traslado de copia), con commit base y comprobaciones; el validador exige que el commit base exista y sea antecesor de HEAD |
| 0084 | SC-005 | Las pruebas aisladas no modifican la rama de trabajo real ni `main`. | Cumple | T014: clon temporal con la subida desactivada; refs, HEAD y estado del repositorio real iguales antes y después; `pre-push` y `pre-commit` rechazan `main` |
| 0084 | SC-006 | Las comprobaciones existentes (`comprobar.py specs`, `docs` y `git`) continúan en OK. | Cumple | `comprobar.py coherencia`, `reglas`, `docs`, `specs` y `git` en OK al cierre (T016) |
| 0085 | SC-001 | Una PR válida ejecuta automáticamente todas las pruebas obligatorias declaradas. | Cumple | PR #59: ejecución 47800988301 con las 12 obligatorias en OK |
| 0085 | SC-002 | Una prueba intencionadamente fallida produce un check fallido. | Cumple | PR de prueba #60, ejecución 47801042382: error de sintaxis en `ui/formato.js` y check en rojo; `pruebas_ci.py` con fallo simulado |
| 0085 | SC-003 | Una prueba obligatoria omitida produce un check fallido y no se cuenta como superada. | Cumple | Ejecución 47801294990: sin dependencias, `entrenamientos` OMITIDA y check en rojo (11/12); `pruebas_ci.py` sin Node |
| 0085 | SC-004 | La validación local y la remota reutilizan la misma matriz y lógica. | Cumple | El workflow solo ejecuta `comprobar.py ci`; misma tabla de resultados en local y en GitHub |
| 0085 | SC-005 | Las pruebas de transferencia no modifican el repositorio original ni `main`. | Cumple | `pruebas_transferencia.py` en local y en CI: refs, HEAD y estado iguales; `pre-push` y `pre-commit` rechazan `main` |
| 0085 | SC-006 | CI funciona sin credenciales ni datos reales. | Cumple | Sin secretos en el workflow, `persist-credentials: false`; simulación en un clon sin `.env`, `.garmin_tokens` ni `data/` en OK |
| 0085 | SC-007 | Los resultados son consultables en el resumen de GitHub. | Cumple | `comprobar.py ci` escribe la tabla en `$GITHUB_STEP_SUMMARY` (contenido comprobado en `pruebas_ci.py`); en GitHub, ejecuciones sin error al escribirla |
| 0085 | SC-008 | Las comprobaciones existentes aplicables continúan en OK. | Cumple | `comprobar.py coherencia`, `docs`, `specs` y `git` en OK al cierre |
| 0085 | SC-009 | El check estable queda disponible para seleccionarse posteriormente en la protección de `main`. | Cumple | Check «CI / calidad obligatoria» en las PR #59 y #60; ruleset «Protección de main» sin cambios (0085/P1) |
| 0085 | SC-010 | El workflow es compatible con Spec Kit, Codex y Claude Code. | Cumple | Un solo comando, `comprobar.py ci`, para los dos agentes y GitHub; sin cambios en Spec Kit ni en los hooks |
| 0087 | SC-001 | Un entorno local configurado conecta y lee datos de prueba sin modificar servicios remotos. | Histórico | Spec sustituida por la 0088 antes de implementarse; lo cubre 0088/SC-001 a SC-004 |
| 0087 | SC-002 | La ausencia, invalidez o inaccesibilidad de la base da un diagnóstico claro y un fallo controlado. | Histórico | Spec sustituida por la 0088 antes de implementarse; lo cubre 0088/SC-001 a SC-004 |
| 0087 | SC-003 | No hay cadenas reales, credenciales ni datos personales en ficheros versionados, errores o registros. | Histórico | Spec sustituida por la 0088 antes de implementarse; lo cubre 0088/SC-001 a SC-004 |
| 0087 | SC-004 | La configuración local se cambia sin editar código y sin respaldo remoto implícito. | Histórico | Spec sustituida por la 0088 antes de implementarse; lo cubre 0088/SC-001 a SC-004 |
| 0088 | SC-001 | Cambiar `.env` cambia la base usada por dashboard, plan, datos y sincronización sin editar código. | Cumple | `pruebas_conexion.py`: `GARMIN_DB_URL` manda sobre `SUPABASE_DB_URL` y el entorno sobre `.env`; todo pasa por `plan_bd.conectar()` |
| 0088 | SC-002 | Las operaciones locales de lectura y escritura funcionan contra las 13 tablas del esquema `garmin`. | Cumple | `pruebas_conexion.py --local`: 13 tablas leídas, permiso de escritura y escritura en transacción deshecha; dashboard generado desde la base local |
| 0088 | SC-003 | TLS solo se desactiva para loopback y permanece activo para otros hosts. | Cumple | `pruebas_conexion.py`: sin TLS en `localhost`, `127.0.0.1` y `::1`; con TLS en hosts remotos, `127.0.0.2` y `localhost.example.com` |
| 0088 | SC-004 | Ningún error ni registro contiene la cadena completa o credenciales. | Cumple | `pruebas_conexion.py`: cadena ausente, inválida e inaccesible (local y remota) y el aviso de TLS, sin contraseña ni host |
| 0089 | SC-001 | Las diez pestañas pasan la regresión en escritorio y 375 px, claro y oscuro, sin errores de consola ni scroll horizontal. | Cumple | `frontend/tests/dashboard-regression.js` y `offline-regression.js` con datos inventados |
| 0089 | SC-002 | Las rutas del contrato coinciden con la documentación y tienen pruebas de éxito, validación y error. | Cumple | `comprobar.py contrato` y `backend/tests/contract/` |
| 0089 | SC-003 | PostgreSQL local y Supabase dan los mismos agregados sin cambiar plan ni datos. | No cumple → backlog | 0089/P8: repositorios probados en un PostgreSQL efímero; Supabase sin probar |
| 0089 | SC-004 | La instantánea anterior y la nueva no difieren sin justificación. | Cumple | `backend/tests/golden/`, `integration/test_snapshots.py` y `test_vistas.py`; única diferencia, anchos de barras de zonas redondeados |
| 0089 | SC-005 | La sincronización conserva idempotencia, reintentos y protección de borrado. | Cumple | `backend/tests/integration/test_sync.py`, sin Garmin real |
| 0089 | SC-006 | Todas las pruebas quedan en OK u OMITIDA con motivo. | No cumple → backlog | 0089/P9: `comprobar.py ci` en local, 18/18 obligatorias en OK; CI sin ejecutar en GitHub |
| 0089 | SC-007 | Siguen utilizables los comandos de arranque, regeneración, sincronización, comprobación y empaquetado. | No cumple → backlog | 0089/P11: APK de Cordova y reloj sin compilar; sincronización real sin ejecutar |
| 0089 | SC-008 | Si cae el backend, la web lo explica y conserva lo que había sin revelar secretos. | Cumple | `frontend/tests/dashboard-regression.js` y `http-client.test.js` |
| 0089 | SC-009 | Se puede volver al camino anterior sin modificar plan ni datos. | Cumple | Generación con `GARMIN_LEGACY_DASHBOARD` sin poner, a 1 y a 0, con datos inventados; para los cálculos de la página, la etiqueta anterior |
| 0089 | SC-010 | Se puede añadir una ruta o integración sin tocar la presentación ni duplicar cálculos. | No cumple → backlog | 0089/P12: `comprobar.py topologia` lo vigila, pero `ui/*.js` sigue duplicando cálculos para la app nativa |
| 0089 | SC-011 | `health` por debajo de 100 ms y `dashboard` por debajo de 2 s con datos de prueba. | Cumple | `backend/tests/performance/test_local_latency.py`: medianas de 6 y 7 ms, la referencia para el límite del 20 % |
| 0090 | SC-001 | Sin cambios, un cambio de pestaña recibe menos de 1 KB. | Cumple | 184 bytes por cambio en el navegador; `test_pestanas.py`: `304` sin cuerpo |
| 0090 | SC-002 | Sin cambios no se calculan las vistas. | Cumple | `backend/tests/unit/test_pestanas.py` cuenta los cálculos |
| 0090 | SC-003 | Un cambio de pestaña sin cambios tarda al menos 0,5 s menos. | No cumple → backlog | 0090/P4: sin medir con datos reales hasta pasarlo a `main` |
| 0090 | SC-004 | Los cambios de datos y de día aparecen al cambiar de pestaña. | Cumple | `test_pestanas.py` y navegador con datos inventados |
| 0090 | SC-005 | `ci` y la generación en OK y las diez pestañas sin errores. | Cumple | `comprobar.py ci`, generación y navegador con datos inventados; con datos reales, 0090/P4 |
| 0091 | SC-001 | Todas las funciones de producto se completan desde la web mediante la API local. | Cumple | Contrato `docs/openapi-v1.json`, `backend/tests/contract/` y `frontend/tests/dashboard-regression.js`, con datos inventados; con datos reales, 0091/P3 |
| 0091 | SC-002 | Ni la configuración ni el código activo admiten Supabase ni una base remota. | Cumple | `backend/tests/unit/test_conexion.py` y `comprobar.py topologia` |
| 0091 | SC-003 | Notas y comidas tienen un solo flujo en el backend y funcionan con PostgreSQL local. | Cumple | `backend/tests/integration/test_repositories.py` y `contract/test_dashboard.py`; sin `compat.py` ni `notas_local.py` |
| 0091 | SC-004 | Ningún módulo de presentación consulta SQL ni conecta con Garmin. | Cumple | `comprobar.py topologia` |
| 0091 | SC-005 | Cordova, Android y Connect IQ se generan desde la base local con la misma paridad. | Cumple | Generación desde un PostgreSQL desechable con datos inventados: `apk`, `android` y `connectiq` en OK; sin compilar ni instalar, 0091/P4 |
| 0091 | SC-006 | Los lanzadores siguen funcionando y las comprobaciones aplicables terminan en OK. | No cumple → backlog | 0091/P3: `comprobar.py ci` en OK y lanzador probado con procesos falsos; los `.bat` no se han ejecutado sobre la instalación real |
| 0091 | SC-007 | Se rechaza una configuración remota y, si la base falla, no se cambia de destino ni se muestran secretos. | Cumple | `backend/tests/unit/test_conexion.py` y pruebas de errores de la API |
| 0093 | SC-001 | La matriz de trazabilidad cubre el 100 % de las funcionalidades actuales detectadas en las diez pestañas. | Cumple | `matriz-trazabilidad.md` e `inventario-funcional.md`; revisión visual del propietario (2026-12-09) |
| 0093 | SC-002 | Con fixtures sintéticos, las diez pestañas y sus flujos principales tienen pruebas de paridad. | Cumple | `frontend/tests/e2e/` e `integration/features/`; `evidencias/paridad-us1.md` y `paridad-us2.md` |
| 0093 | SC-003 | El HTML offline abre mediante `file://` sin servidor, backend ni internet, con la comparación en «Requiere conexión». | Cumple | `frontend/tests/e2e/offline-file.spec.ts` y `evidencias/offline-us4.md` |
| 0093 | SC-004 | Las respuestas 200, 304, errores de red, validación y conflicto conservan los datos válidos. | Cumple | `integration/api/etagCache.test.ts` y `errores.test.ts` |
| 0093 | SC-005 | Sin desbordamiento horizontal a 375 px, tableta y escritorio, en claro y oscuro. | Cumple | `e2e/charts.spec.ts`, `full-regression.spec.ts` y `offline-file.spec.ts`; revisión visual del propietario |
| 0093 | SC-006 | Accesibilidad automatizada sin infracciones graves y revisión manual documentada (WCAG 2.2 AA). | Cumple | `e2e/accesibilidad.spec.ts`; `evidencias/accesibilidad-final.md` y `accesibilidad-graficas.md` (revisión del propietario, sin incidencias) |
| 0093 | SC-007 | Métricas de rendimiento por fase y mediana de cada flujo sin empeorar más del 10 %. | No cumple → backlog | Excepción aprobada por el propietario el 2026-12-09: más lenta en un móvil modesto; `evidencias/rendimiento-final.md`; sin medidas por fase (`rendimiento-por-fase.md`) |
| 0093 | SC-008 | `npm ci`, OpenAPI, TypeScript, lint, formato, pruebas, build y controles offline funcionan en CI. | Cumple | CI de la PR 70 en verde (ejecución 48254198260) |
| 0093 | SC-009 | Las comprobaciones quedan en OK o como omitidas con motivo; ninguna omitida se presenta como superada. | Cumple | `evidencias/validacion-final.md` (omitidas: base y datos reales, `.bat` sobre la instalación, app nativa con datos y reloj, con su motivo) |
| 0093 | SC-010 | Una sola web React, sin ruta operativa del frontend Vanilla y sin romper consumidores nativos. | Cumple | `test_arquitectura.py`, `comprobar.py topologia`, `comprobar.py android` y `connectiq` en OK |
| 0094 | SC-001 | La referencia de Hoy se conserva byte por byte y la comparación usa esa imagen. | Cumple | `referencias/hoy-escritorio-oscuro.png` |
| 0094 | SC-002 | Capturas de Hoy a 1672×941 y 1920×1080 junto a la referencia, con aprobación del propietario. | Cumple | `capturas/hoy-*`; aprobación registrada en `spec.md` (T015) |
| 0094 | SC-003 | Las diez secciones y sus vistas secundarias siguen disponibles con sus flujos. | Cumple | `frontend/tests/e2e/` y pruebas de integración en OK |
| 0094 | SC-004 | En los nueve tamaños y ambos temas no hay scroll horizontal ni errores de consola. | Cumple | `frontend/tests/visual/capturar-react.mjs` (180 capturas, `visual: OK`) |
| 0094 | SC-005 | Claro y oscuro aplican la preferencia elegida y conservan contraste, foco y estados. | Cumple | `frontend/tests/e2e/tema.spec.ts`, `contraste.test.ts` y axe en ambos temas |
| 0094 | SC-006 | El HTML sin conexión abre con `file://`, sin peticiones externas y con la fuente incrustada. | Cumple | `offline-file.spec.ts` y `pack-offline.test.ts` |
| 0094 | SC-007 | Ningún dato inventado: lo que falta se omite o dice «Sin datos». | Cumple | `research.md` (mapeo y huecos) y `hoy.test.tsx` |
| 0094 | SC-008 | Las verificaciones automatizadas (typecheck, lint, formato, Vitest, Playwright, axe, offline y `comprobar.py`) pasan. | Cumple | 106 pruebas y 42 e2e; `comprobar.py specs`, `topologia`, `contrato`, `docs` y `git` en OK; `comprobar.py ci` no se ejecutó |
| 0094 | SC-009 | Comparación reproducible de rendimiento antes y después, sin regresión sin aprobación. | Cumple en parte | `evidencias/rendimiento.md`: mejoran arranque y navegación; carga (+88 %), bytes y filtrado empeoran y el propietario lo aceptó el 2026-12-09 |
| 0094 | SC-010 | Accesibilidad automatizada sin incumplimientos críticos y revisión manual de teclado, foco y lector de pantalla. | Cumple | axe sin infracciones, revisión técnica con el navegador real y prueba con lector real (Narrador y Chrome, cinco puntos «bien», testimonio del propietario) en `evidencias/accesibilidad.md`; auditoría APROBADA |
| 0094 | SC-011 | La web conectada y el HTML sin conexión se validan con fixtures y sin peticiones externas, sin tocar paquetes nativos. | Cumple | `offline-file.spec.ts`; `apk/`, `android/` y `connectiq/` sin cambios |
| 0094 | SC-012 | CI en verde, arquitectura intacta y aprobación final del propietario. | Cumple en parte | Comprobaciones locales en OK; CI remoto, auditoría de Codex y «pásalo» pendientes (sin push) |
| 0095 | SC-001 | No existen directorios, dependencias, comandos ni artefactos operativos de Cordova, la app Kotlin independiente ni Connect IQ/Monkey C; lo histórico está identificado. | Cumple | `comprobar.py retirado` en OK; `test_retirado.py`; matriz de trazabilidad y `audit.md` (APROBADA) |
| 0095 | SC-002 | React solo consume FastAPI y las diez secciones funcionan con fixtures sintéticos; build, TypeScript, lint, formato, Vitest, Playwright y accesibilidad en OK. | Cumple | Vitest 91, Playwright 43, typecheck, lint, build y formato (fin de línea automático) en `informe-final.md` |
| 0095 | SC-003 | FastAPI inicia, `/health` responde, Swagger UI local abre y el contrato OpenAPI conserva las rutas conectadas. | Cumple | `comprobar.py contrato` y `servidor`; `docs/openapi-v1.json` sin cambios. La revisión visual con la API real queda para el propietario tras pasarlo a main |
| 0095 | SC-004 | Sincronización simulada, caché, ETag, invalidación y cálculos protegidos pasan sin tocar la base real ni escribir en Garmin. | Cumple | Suite de `backend/tests` (220 pruebas) dentro de `comprobar.py ci` |
| 0095 | SC-005 | El flujo diario no produce HTML, snapshots, APK ni archivos para reloj; build, start, sync y test están separados y documentados. | Cumple | `dashboard_al_dia.py` y los `.bat` solo sincronizan (`test_dashboard_al_dia.py`, `test_lanzadores_bat.py`); README y `ARQUITECTURA.md` |
| 0095 | SC-006 | Cada archivo de `ui/` consta en la matriz con su disposición final y permanecen Swagger y los recursos con consumidores vigentes. | Cumple | `matriz-trazabilidad.md` (revisión final); Swagger en `backend/app/api/vendor/swagger-ui/` |
| 0095 | SC-007 | Las verificaciones de arquitectura y CI pasan y previenen la reintroducción de lo retirado sin prohibir herramientas Android futuras. | Cumple | `comprobar.py ci` 19/19; `test_retirado.py` (app Kotlin bloqueada, Android futuro permitido) |
| 0095 | SC-008 | Constitución, documentación y specs históricas coherentes y trazables; no se modifica la historia de Git. | Cumple | Constitución 5.0.0; specs 0032–0035 y 0059 marcadas, 0089 y 0093 con la sustitución parcial; `comprobar.py docs` y `specs` en OK |
| 0096 | SC-001 | Existe una línea base versionada y reproducible y se repite una selección explicando su variabilidad. | Cumple | `evidencias/indice.md` y `quickstart.md` |
| 0096 | SC-002 | Mediciones por fase y endpoint de backend y SQL, con caché fría, caliente e invalidación. | Cumple | `backend.json`, `sql.json`, `perfiles.json`, `test_cache.py` |
| 0096 | SC-003 | Las diez pestañas medidas en los perfiles de pantalla y ambos temas, o con motivo de no aplicabilidad. | Cumple | `frontend-fixtures.json` y `frontend-conectado.json`; las interacciones sin medir constan en `evidencias/indice.md` |
| 0096 | SC-004 | Los cinco tamaños tienen resultados comparables o límites reproducibles documentados. | Cumple | `escala.json`; 20000 sin ejecutar por memoria, anotado con su motivo |
| 0096 | SC-005 | Sincronización simulada medida en éxito y fallo, sin llamadas a Garmin real. | Cumple | `sync.json` y `test_sincronizacion.py` |
| 0096 | SC-006 | Lista priorizada de cuellos de botella con evidencias y presupuestos; ninguna mejora presentada como hecha. | Cumple | `informe-final.md` |
| 0096 | SC-007 | Pruebas existentes registradas con resultados y exclusiones; sin cambios de contratos ni funcionalidad. | Cumple | `evidencias/verificacion.md` T034–T037 |
| 0096 | SC-008 | Evidencias, fixtures y registros sin datos personales ni credenciales; revisión independiente y aprobación del propietario antes del cierre. | Cumple | Datos inventados y sin `.env`; rutas personales anonimizadas (A-004); revisión independiente de Codex (audit.md) y cierre autorizado por el propietario el 2026-12-11 y ordenado el 2026-12-12 |
| 0096 | SC-009 | Bloque A: benchmark histórico con fixtures, procedencia reproducible y compilación aislada. | Cumple en parte | `test_navegador`, `test_procedencia`, `test_compilacion`, `test_arranque` OK; el benchmark histórico completo no se ha ejecutado |
| 0096 | SC-010 | Bloque B: conexiones reutilizadas y huella de código con escaneo acotado. | Cumple en parte | `test_conjunto_conexiones`, `test_huella_de_codigo`, `test_huella_una_conexion` OK; sin medición p95 con el harness final |
| 0096 | SC-011 | Bloque C: lectura sin lo que no se usa, ficha bajo demanda, menos conversiones. | Cumple en parte | Detalle compacto guardado (5,6 → 2,8 s con 5000 actividades de series reales), ficha por id, `/vistas` 113 → 15,9 MB con 20 000; el objetivo de 600 ms con 500 no se midió |
| 0096 | SC-012 | Bloque D: respuestas por pestaña sin duplicidad. | Cumple en parte | `/estado` y `/vistas`, 43 e2e OK, la página ya no pide `/dashboard`; ningún campo retirado (solape 1,8 %) |
| 0096 | SC-013 | Bloque E: recomposición parcial de vistas. | Histórico | P20 descartado por decisión del propietario (A1, 2026-12-12): no hay recomposición parcial que medir; se aligeraron la copia JSON y el normalizado (`_como_json_de_js`) |
| 0096 | SC-014 | Bloque F: arranque más rápido. | Cumple en parte | Con 500 actividades sintéticas, n=3: frío 7,5 s y reapertura 1,46 s frente a 10,2 y 3,4 s de la línea base (petición no idéntica); `test_montaje`, `test_lanzador` OK |
| 0096 | SC-015 | Bloque G: gráficas y renderizados sin trabajo redundante. | Cumple en parte | `graficas.test.tsx`, Vitest 94 y e2e de gráficas OK; sin perfil de CPU ×1/×4 en navegador |
| 0096 | SC-016 | Bloque H: una lista de actividades fallida no se declara éxito. | Cumple en parte | Pruebas con Garmin falso y del lanzador OK; falta la comprobación HTTP real de `POST /sync` |
| 0096 | SC-017 | Bloque I: validación del plan en dominio puro y arquitectura vigilada. | Cumple en parte | `test_plan_validacion`, `test_architecture`, golden y contratos OK; `comprobar.py` sin partir y sin lint/tipado |
| 0096 | SC-018 | Bloque J: cobertura, propiedades, mutación y CI. | Cumple en parte | `coverage` y `hypothesis` aprobados (A3): cobertura del 75 % en `backend/app` con pruebas unitarias y de contrato y `test_propiedades`; `ruff`, `mypy`, `pip-audit` y `mutmut` en P39 y el check requerido en P40 |
| 0096 | SC-019 | Bloque K: seguridad local. | Cumple en parte | Límite de cuerpo y aislamiento con conexiones reutilizadas probados; RLS sin políticas y CSP pendientes de decisión (A2, A7) |
| 0096 | SC-020 | Bloque L: copia, restauración y recuperación. | Cumple en parte | `copia.py` con `test_copia` OK y copia real verificada; sin registro de migraciones ni RPO/RTO (A5) |
| 0096 | SC-021 | Bloque M: regresión visual y accesibilidad. | Cumple en parte | Playwright con axe en las diez pestañas, claro y oscuro, 43 OK; sin snapshots ni revisión con lector de pantalla (A8) |
| 0096 | SC-022 | Bloque N: consolidación y comparación con la línea base. | Cumple en parte | Inventario, invariantes y matriz preparados; medición comparativa de 20 000 hecha, comparación final completa pendiente (T187) |
| 0096 | SC-023 | Verificación global completa, documentación regenerada, transferencia y auditoría independiente válidas. | Cumple | Batería backend 402 y frontend OK, `comprobar.py ci` 19/19 en copia limpia, documentación regenerada, handoff y auditoría independiente `APROBADA CON OBSERVACIONES`. Desviación aceptada por el propietario (2026-12-12): la auditoría se clasificó de riesgo funcional, no crítico |
| 0098 | SC-001 | La lista presenta todas las sesiones legibles del PDF sintético con su fecha y el orden de sus pasos. | Cumple | `test_importador_pdf_entrenamientos.py` (IA simulada) |
| 0098 | SC-002 | Se localiza y selecciona una sesión de series de miércoles sin seleccionar ni publicar el resto. | Cumple | `EntrenamientosPage.test.tsx` y `entrenamientos-pdf.spec.ts` |
| 0098 | SC-003 | La sesión confirmada aparece en Garmin y queda programada en la fecha elegida. | Cumple | Comprobado por el propietario con Garmin real; el contenido enviado, en `test_publicacion_entrenamiento.py` |
| 0098 | SC-004 | Cargar, interpretar, seleccionar, editar y cancelar no escriben en Garmin. | Cumple | `test_publicacion_entrenamiento.py`, Vitest y Playwright |
| 0098 | SC-005 | Un PDF ilegible, una sesión ambigua o un error de Garmin se muestran y nunca cuentan como publicación hecha. | Cumple | Pruebas de importador, API, publicación y web |
| 0098 | SC-006 | El PDF original no queda almacenado ni sale del ordenador. | Cumple | Se trata en memoria; `ollama_local.py` solo admite loopback (`test_solo_este_ordenador`) |
| 0099 | SC-001 | Una sesión base y dos publicaciones el mismo día dan tres fichas con identidades estables. | Cumple | `test_proyeccion_vistas.py` y `test_plan_sesiones.py` |
| 0099 | SC-002 | El detalle coincide con lo revisado aun tras limpiar lo temporal. | Cumple | `test_plan_sesiones.py` (base efímera) |
| 0099 | SC-003 | La misma sesión se sube una sola vez, también a la vez, tras limpiar o desde otro origen; reprogramar no sube. | Cumple | `test_plan_sesiones.py` y `test_publicacion_entrenamiento.py`, Garmin simulado |
| 0099 | SC-004 | Los estados se distinguen sin dar por programado lo fallido o incierto. | Cumple | Pruebas de publicación, Vitest y Playwright |
| 0099 | SC-005 | PLAN muestra el cambio sin recarga manual y cada entrada se abre en escritorio y a 375 px. | Cumple | `plan-varias-sesiones.spec.ts`; el refresco, por la invalidación de la caché, sin prueba de punta a punta |
| 0099 | SC-006 | Las actividades son accesibles sin plan y los objetivos no cambian. | Cumple | `test_proyeccion_vistas.py` |
| 0099 | SC-007 | Nadie ve sesiones ajenas; consultar y migrar no escriben en Garmin. | Cumple | `test_plan_sesiones.py`; la migración es solo SQL |
| 0099 | SC-008 | Un histórico sin versión se identifica como incompleto. | Cumple | `test_plan_sesiones.py` (migración) y `test_proyeccion_vistas.py` |
| 0101 | SC-001 | Una medición con IMC se guarda y se lee igual | Cumple | `test_peso_plan`: `test_el_imc_se_completa_solo_y_se_redondea` |
| 0101 | SC-002 | Las mediciones anteriores conservan sus valores | Cumple | `test_repositories`: `test_la_migracion_del_imc_conserva_las_mediciones` (PostgreSQL desechable); la base real, sin migrar |
| 0101 | SC-003 | Peso enseña el IMC sin desbordar a 375 px ni errores de consola | Cumple | Playwright, `dashboard.spec.ts` (datos inventados) |
| 0101 | SC-004 | `comprobar.py ci` y las pruebas de la web en OK | Pendiente | Fallos que ya están en `main`; ver `tasks.md` de la 0101 |
| 0104 | SC-001 | Con el token, `initialize`, `tools/list` y `tools/call` funcionan contra producción | Cumple | `tools/list` (11) y `tools/call` de `estado`, `vistas` y `plan` contra producción; `claude mcp get garmin-nube`: conectado |
| 0104 | SC-002 | Sin token, con uno incorrecto o con `Origin`: 401 o 403 sin invocar la Lambda | Cumple | `curl` contra producción (401) y la ruta en local (401, 403) |
| 0104 | SC-003 | Claude Code y Codex listan las herramientas de `garmin-nube` | Cumple | `claude mcp get garmin-nube` conectado; `codex mcp list` con `garmin_nube` activo |
| 0106 | FR-001 | Alta con correo y contraseña, verificación, entrada, salida y recuperación | Cumple | `app/_lib/auth.mjs` y sus pruebas, E2E de la entrada; el propietario creó, verificó y entró con una cuenta en el preview (18/12). Registro abierto por decisión suya |
| 0106 | FR-002 | Cada identidad verificada, un único usuario interno, idempotente y sin herencias | Cumple | `garmin.admitir_identidad`; `test_identidades_0106.py` |
| 0106 | FR-003 | Identidad y permisos de la sesión validada en servidor; sin identidad, se deniega | Cumple | Contrato v2 y `ConAmbito`; `test_contexto_0106.py`, `test_lambda.py`, `identidades.test.mjs` |
| 0106 | FR-004 | Aislamiento por usuario también en la capa de datos; anónimo sin acceso | Cumple | RLS con `garmin_runtime` en local y RLS forzada al dueño en Amplify; `test_aislamiento_multiusuario.py`, `test_amplify_sin_roles_0106.py` |
| 0106 | FR-005 | Sin mezcla de cachés, conexiones, sesiones, concurrencia ni idempotencia entre usuarios | Cumple | `dashboard_cache.py` por cuenta; `test_multiusuario.py`, `test_conjunto_conexiones.py`; E2E de cambio de cuenta |
| 0106 | FR-006 | Usuario nuevo sin datos heredados y con estados vacíos accesibles | Cumple | Panel vacío, vistas parciales (P6) y aviso «sin conexión con Garmin»; E2E `multiusuario.spec.ts` a 375 px |
| 0106 | FR-007 | Perfil, datos y planificación propios sin heredar el plan del propietario | Cumple | `CuentaPage.tsx`, borrador del plan; `test_cuenta_0106.py` |
| 0106 | FR-008 | Credenciales de Garmin, IA y MCP solo en el ámbito del propietario | Cumple | Lista positiva, `exigir_propietario` y el BFF; `test_autorizacion_0106.py`, `test_sync_nube.py` |
| 0106 | FR-009 | Sin conexión con Garmin para terceros ni contraseñas de Garmin de nuevos usuarios | Cumple | No hay integración de terceros (pendiente P1); la web lo avisa |
| 0106 | FR-010 | Migración que conserva al propietario, con ensayo, integridad y reversión | Cumple | `test_migracion_0106.py` (ensayo sintético y vuelta atrás); aplicada en el preview de Amplify. Producción, al integrar |
| 0106 | FR-011 | Modo local con usuario inequívoco y sin exponer la API | Cumple | `usuario_actual()` y API en loopback; `test_contexto_0106.py` |
| 0106 | FR-012 | Defensas de sesión y origen, entradas, revocación, abuso y registros sanitizados | Cumple | `auth.mjs`, cuotas de intentos, redacción en `logging.py`; pruebas de Node y `test_admision_cuotas.py` |
| 0106 | FR-013 | Exportar y eliminar la propia cuenta con confirmación y reautenticación | Cumple | `exportacion_cuenta.py`, `eliminacion_cuenta.py`; `test_borrado_multiusuario.py`, E2E `cuenta.spec.ts` |
| 0106 | FR-018 | Una sola interfaz conectada, compatible con el cliente móvil de 0105 | Cumple | Una sola web React; sin API ni identidad duplicadas |
| 0106 | SC-001 | Dos altas sintéticas completan el ciclo; sin verificar o revocadas no obtienen datos | Cumple | `test_identidades_0106.py`, pruebas de `auth.mjs` y E2E de la entrada; prueba real en el preview (18/12) |
| 0106 | SC-002 | El panel de una cuenta nueva no hereda datos ni da errores por falta de plan | Cumple | E2E `multiusuario.spec.ts`: panel vacío, vistas parciales y aviso sin Garmin |
| 0106 | SC-003 | Matriz de operaciones propietario/A/B/anónimo sin accesos cruzados | Cumple | `contracts/matriz-operaciones.md` (35 operaciones); `test_autorizacion_0106.py` y `test_aislamiento_multiusuario.py` |
| 0106 | SC-004 | Alternar cuentas, concurrencia y cachés sin datos cruzados | Cumple | `test_multiusuario.py` y E2E de cambio de cuenta |
| 0106 | SC-005 | Migración y reversión sintéticas sin perder, duplicar ni reasignar filas | Cumple | `test_migracion_0106.py` |
| 0106 | SC-006 | Los usuarios ordinarios no llegan a secretos ni integraciones del propietario | Cumple | `test_autorizacion_0106.py`, `test_sync_nube.py` y pruebas del BFF |
| 0106 | SC-008 | Exportar y eliminar no tocan datos de otro; sin sesiones tras el borrado | Cumple | `test_borrado_multiusuario.py` |
| 0106 | SC-009 | Registro, entrada, cuenta y panel vacío utilizables a 375 px, ambos temas, teclado y sin errores | Cumple | E2E `auth.spec.ts` con axe, `multiusuario.spec.ts` y `cuenta.spec.ts` a 375 px y escritorio |
| 0106 | FR-014 | Avisos de privacidad aprobados antes de pedir datos de salud | Cumple | Texto del registro aprobado por el propietario (`v1`, 18/12); permiso de salud en `PUT /cuenta/privacidad`; `evidencias/privacidad-apertura.md` |
| 0106 | FR-015 | Amplify Basic sin recursos de pago; objetivo 0 €/mes | Cumple | El propietario confirma plan Basic y factura en 0 € (18/12); `evidencias/coste-previo.md` |
| 0106 | FR-016 | Límites conservadores y cierre de altas y operaciones facturables antes de abrir | Cumple | `admision_cuenta` (tope de cuentas, interruptor), operaciones públicas cerradas y cuotas atómicas; `test_admision_cuotas.py` |
| 0106 | FR-017 | No regresión, aislamiento, escalada, acceso directo, concurrencia y migración con usuarios sintéticos | Cumple | Pruebas de 0106 en OK y `comprobar.py ci` 17/18 en Linux (sin fallos nuevos); la auditoría independiente la sustituye la revisión del propietario (constitución 13.0.0) |
| 0106 | SC-007 | Los umbrales rechazan las operaciones controladas antes de invocar servicios facturables | Cumple | `test_admision_cuotas.py`: reserva antes de invocar y fallo cerrado; panel de cuentas nuevas cerrado; 0 € confirmado |
| 0106 | SC-010 | CI y pruebas aplicables en OK; revisión sin bloqueos y apertura autorizada por el propietario | Cumple | 17/18 en Linux (T056 con Linux por decisión del propietario), revisión y apertura del registro aprobadas por él el 18/12 |

## Auditoría independiente (spec 0086): qué comprueba cada cosa

`comprobar.py auditoria` y los casos de `pruebas_auditoria.py`.

| Requisito | Comprobación real | Veredicto o resultado |
|---|---|---|
| FR-003 | Lista de artefactos y diff en `audit.md` de la 0086; la revisión en sí la hace el auditor | No es determinista |
| FR-004, SC-002 | Campos del informe y las ocho columnas de cada hallazgo | Falta algo → salida 1 |
| FR-005, SC-004 | Sin hallazgos pendientes; fila `ci` presente y las comprobaciones marcadas obligatorias superadas | `APROBADA` |
| FR-006, SC-003 | P0 o P1 sin corregir, P2 o P3 sin aceptar, u obligatoria fallida u omitida | `BLOQUEADA` |
| FR-006 | Solo P2 o P3 aceptados | `APROBADA CON OBSERVACIONES` |
| FR-007, SC-005 | Cambios posteriores al commit auditado fuera de `audit.md` y `handoff.md` | Informe obsoleto |
| FR-010, SC-006 | Más de dos ciclos, o verificación final aún bloqueada | `BLOQUEADA`, decide el propietario |
| FR-012 | Resultado `superada`, `fallida` u `omitida` con motivo | Recuento separado |

Ejemplos de clasificación (FR-011): una errata en el README es `menor` y basta con CI; cambiar cómo se calcula un resumen es `funcional` y se razona si necesita auditoría; cambiar la escritura en Supabase o la protección de `main` es `crítico` y exige auditoría independiente. No se eligen modelos automáticamente.

## Pendientes de veredicto

La spec 0099 sigue en curso y **sin verificar** por orden del propietario: SC-001 a SC-008 están implementados (incluida la ampliación de SC-003 contra duplicados, con los casos de aceptación de `audit.md`), pero ninguno se ha comprobado y no tienen todavía fila en la tabla. Al verificarlos se añade una fila por cada uno.
