// Comprobación del dashboard en un navegador sin ventana (spec 0016).
// Lo lanza `comprobar.py navegador`, que arranca Edge o Chrome con --remote-debugging-port y lo cierra al terminar.
// Uso: node comprobar_navegador.js <puerto> <url file:///…/dashboard.html> [opciones en JSON]
// Con {"conectado":true,…} comprueba el frontend conectado (spec 0089, T023).
// Sin dependencias: usa fetch y WebSocket de Node (v22 o superior). Imprime un JSON {errores, avisos, resumen}.

const [puerto, url, opciones] = process.argv.slice(2);
const OP = opciones ? JSON.parse(opciones) : {};
const errores = [], avisos = [], resumen = {pestanas: 0, vistas: []};
const LIMITE_MS = OP.conectado ? 150000 : 60000, MIN_TEXTO = 100;
// Al estar conectada, cada pestaña vuelve a pedir los datos a la API
const PAUSA_MS = OP.conectado ? 500 : 120;
let paso = 'conectando con el navegador';

const fin = (codigo) => { process.stdout.write(JSON.stringify({errores, avisos, resumen})); process.exit(codigo); };
setTimeout(() => { errores.push(`tiempo agotado (${LIMITE_MS / 1000} s) mientras: ${paso}`); fin(1); }, LIMITE_MS).unref();

// Lo que se ejecuta dentro de la página: pulsa cada pestaña y mide lo que se ve. Devuelve datos, no texto de la página
// salvo unas pocas palabras alrededor de un valor raro.
const EN_PAGINA = async (ancho, oscuro, pausa) => {
  const espera = (ms) => new Promise(r => setTimeout(r, ms));
  const MALO = /\b(undefined|NaN)\b|\[object Object\]/i;  // i: los títulos van en mayúsculas por CSS
  const contexto = (t, m) => t.slice(Math.max(0, m.index - 30), m.index + m[0].length + 30).replace(/\s+/g, ' ').trim();
  // Luminancia aproximada (0 negro, 1 blanco) de un color rgb()/rgba() calculado
  const lum = (c) => { const v = (c.match(/[\d.]+/g) || [255, 255, 255]).map(Number); return (0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]) / 255; };
  // Spec 0058: «Sincronizar con Garmin» solo existe con el programa local; en el fichero suelto no debe verse
  const sb = document.getElementById('sincro');
  const out = {pestanas: [], ficha: null, tema: null, sincro: !!sb && !sb.hidden && getComputedStyle(sb).display !== 'none'};  // es fijo: offsetParent siempre es null
  if (oscuro) {  // spec 0020: tema oscuro
    document.documentElement.setAttribute('data-theme', 'dark'); await espera(60);
    const cs = getComputedStyle(document.body);
    out.tema = {fondo: lum(cs.backgroundColor), texto: lum(cs.color)};
  }
  const botones = [...document.querySelectorAll('#tabs > button[data-t]')];
  for (const b of botones) {
    const id = b.dataset.t; b.click(); await espera(pausa);
    const el = document.getElementById(id);
    const visible = !!el && el.offsetParent !== null;
    const texto = visible ? el.innerText : '';
    const m = texto.match(MALO);
    // Contenedores con id dentro de una tarjeta que se han quedado vacíos: gráficas sin dibujar (spec 0020)
    // Solo div: dentro de los SVG hay elementos con id vacíos a propósito (p. ej. la línea de la cruz, #cx)
    const vacios = visible ? [...el.querySelectorAll('.card div[id]:not([role="alert"])')].filter(x => !x.innerHTML.trim()).map(x => x.id) : [];
    out.pestanas.push({id, nombre: b.textContent.trim(), visible, largo: texto.trim().length, vacios,
      raro: m ? contexto(texto, m) : null,
      // Se compara con el ancho fijo de la vista: en móvil, si algo desborda, el navegador amplía innerWidth
      scrollX: document.documentElement.scrollWidth > ancho + 1});
  }
  // Ficha del día: desde el calendario de la pestaña Plan, hoy o el primer día con plan del mes
  const plan = botones.find(b => b.dataset.t === 'pl');
  if (plan) {
    plan.click(); await espera(pausa);
    const hoy = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
    const celda = document.querySelector(`#cal .cc[data-k="${hoy}"]`) || document.querySelector('#cal .cc[data-k] .chip2')?.closest('.cc');
    if (celda) {
      celda.click(); await espera(120);
      const dr = document.getElementById('dr'), drc = document.getElementById('drc');
      const texto = drc ? drc.innerText : '';
      const m = texto.match(MALO);
      out.ficha = {dia: celda.dataset.k, abierta: !!dr && getComputedStyle(dr).display !== 'none',
        queHacer: /qu[eé] hacer/i.test(texto), raro: m ? contexto(texto, m) : null};
      if (typeof closeAct === 'function') closeAct();
    }
  }
  botones[0]?.click();
  return out;
};

// La página de React con el snapshot dentro (spec 0093): mismo resultado que EN_PAGINA
const EN_PAGINA_REACT = async (ancho, oscuro) => {
  const espera = (ms) => new Promise(r => setTimeout(r, ms));
  const MALO = /\b(undefined|NaN)\b|\[object Object\]/i;
  const contexto = (t, m) => t.slice(Math.max(0, m.index - 30), m.index + m[0].length + 30).replace(/\s+/g, ' ').trim();
  const lum = (c) => { const v = (c.match(/[\d.]+/g) || [255, 255, 255]).map(Number); return (0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]) / 255; };
  const lista = async () => {
    for (let i = 0; i < 50 && (!document.querySelector('main') || document.querySelector('main [role="status"] .sr-only')); i++) await espera(100);
    await espera(150);
  };
  await lista();
  const out = {pestanas: [], ficha: null, tema: null,
    sincro: [...document.querySelectorAll('button')].some(b => /Sincronizar con Garmin/.test(b.textContent))};
  if (oscuro) {
    document.documentElement.setAttribute('data-theme', 'dark'); await espera(60);
    const cs = getComputedStyle(document.body);
    out.tema = {fondo: lum(cs.backgroundColor), texto: lum(cs.color)};
  }
  const enlaces = [...document.querySelectorAll('nav#secciones a')];
  for (const a of enlaces) {
    const nombre = a.textContent.trim();
    a.click(); await lista();
    // La web marca la pestaña activa al terminar de montarla: con datos reales puede tardar más que la espera fija
    for (let i = 0; i < 40 && a.getAttribute('aria-current') !== 'page'; i++) await espera(100);
    const el = document.querySelector('main');
    // Los avisos de arriba no cuentan como contenido de la pestaña
    const avisos = [...el.querySelectorAll(':scope > [role="status"], :scope > details')]
      .filter(x => x.tagName !== 'DETAILS' || /^El plan tiene/.test(x.innerText));
    const texto = el.innerText;
    const m = texto.match(MALO);
    out.pestanas.push({id: nombre, nombre, visible: a.getAttribute('aria-current') === 'page',
      largo: texto.trim().length - avisos.reduce((n, x) => n + x.innerText.trim().length, 0),
      vacios: [...el.querySelectorAll('div[role="img"]')].filter(x => !x.innerHTML.trim()).map(x => x.getAttribute('aria-label')),
      raro: m ? contexto(texto, m) : null,
      scrollX: document.documentElement.scrollWidth > ancho + 1});
  }
  location.hash = '#/plan'; await lista();
  const celda = document.querySelector('main button[aria-current="date"]:not([disabled])')
    || document.querySelector('main button:not([disabled]) .border-l-2')?.closest('button');
  if (celda) {
    const dia = celda.getAttribute('aria-label');
    celda.click(); await espera(250);
    const ficha = document.querySelector('[role="dialog"]');
    const texto = ficha ? ficha.innerText : '';
    const m = texto.match(MALO);
    out.ficha = {dia, abierta: !!ficha, queHacer: /qu[eé] hacer/i.test(texto), raro: m ? contexto(texto, m) : null};
  }
  location.hash = '#/hoy'; await espera(100);
  return out;
};

// Texto de cada pestaña, para comparar con la página de siempre
const TEXTOS = async (pausa) => {
  const espera = (ms) => new Promise(r => setTimeout(r, ms)), out = {};
  for (const b of document.querySelectorAll('#tabs > button[data-t]')) {
    b.click(); await espera(pausa);
    out[b.dataset.t] = document.getElementById(b.dataset.t).innerText;
  }
  return out;
};

// Crear, cambiar y borrar una nota; apuntar y borrar una comida
const APUNTES = async () => {
  const espera = (ms) => new Promise(r => setTimeout(r, ms));
  const q = (s) => document.querySelector(s), fallos = [];
  const hay = (caja, texto) => q(caja).innerText.includes(texto);
  const ir = async (t) => { q(`#tabs > button[data-t="${t}"]`).click(); await espera(900); };
  const borrar = (caja, texto) => [...document.querySelectorAll(`${caja} .nota`)].find(f => f.innerText.includes(texto));
  window.confirm = () => true;
  await ir('no');
  q('#ntexto').value = 'Nota de la regresión'; q('#nnueva button').click(); await espera(900);
  if (!hay('#no', 'Nota de la regresión')) fallos.push('la nota nueva no aparece');
  borrar('#no', 'Nota de la regresión')?.querySelector('[data-ed]').click();
  const area = q('#no .nota textarea');
  if (area) { area.value = 'Nota cambiada'; q('#no [data-ok]').click(); await espera(900); }
  if (!hay('#no', 'Nota cambiada')) fallos.push('el cambio de la nota no se ve');
  borrar('#no', 'Nota cambiada')?.querySelector('[data-del]').click(); await espera(900);
  if (hay('#no', 'Nota cambiada')) fallos.push('la nota no se borra');
  await ir('nu');
  const comida = q('#cmnueva textarea');
  comida.value = 'Comida de la regresión'; comida.dispatchEvent(new Event('input', {bubbles: true}));
  q('#cmnueva button').click(); await espera(1200);
  if (!hay('#cm', 'Comida de la regresión')) fallos.push('la comida nueva no aparece');
  const fila = borrar('#cm', 'Comida de la regresión');
  [...(fila ? fila.querySelectorAll('button') : [])].find(b => /Borrar/.test(b.textContent))?.click(); await espera(1200);
  if (hay('#cm', 'Comida de la regresión')) fallos.push('la comida no se borra');
  return fallos;
};

async function principal() {
  const lista = await (await fetch(`http://127.0.0.1:${puerto}/json/list`)).json();
  const pagina = lista.find(t => t.type === 'page');
  if (!pagina) { errores.push('el navegador no tiene ninguna página abierta'); return fin(1); }
  const ws = new WebSocket(pagina.webSocketDebuggerUrl);
  await new Promise((ok, mal) => { ws.onopen = ok; ws.onerror = () => mal(new Error('no se pudo abrir el WebSocket')); });

  let n = 0; const pendientes = new Map(), oyentes = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pendientes.has(msg.id)) {
      const {ok, mal} = pendientes.get(msg.id); pendientes.delete(msg.id);
      msg.error ? mal(new Error(msg.error.message)) : ok(msg.result);
    } else if (msg.method) oyentes.forEach(f => f(msg));
  };
  const cdp = (method, params = {}) => new Promise((ok, mal) => { const id = ++n; pendientes.set(id, {ok, mal}); ws.send(JSON.stringify({id, method, params})); });

  let vista = '', esperados = false;  // esperados: los errores de red que provoca la propia prueba
  oyentes.push((m) => {
    if (esperados && m.method === 'Log.entryAdded') return;
    if (m.method === 'Runtime.exceptionThrown') {
      const d = m.params.exceptionDetails;
      errores.push(`[${vista}] excepción de JavaScript: ${(d.exception && d.exception.description || d.text || '').split('\n')[0]} (línea ${d.lineNumber + 1})`);
    } else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') {
      errores.push(`[${vista}] console.error: ${m.params.args.map(a => a.value ?? a.description ?? '').join(' ').slice(0, 160)}`);
    } else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') {
      errores.push(`[${vista}] error del navegador: ${m.params.entry.text.slice(0, 160)}`);
    }
  });
  await cdp('Runtime.enable'); await cdp('Page.enable'); await cdp('Log.enable');
  // El «hoy» de los datos inventados, para que la prueba dé lo mismo cualquier día
  if (OP.hoy) await cdp('Page.addScriptToEvaluateOnNewDocument', {source: `(()=>{const R=Date,base=new R('${OP.hoy}').getTime(),t=R.now(),ya=()=>base+R.now()-t;
    Date=class extends R{constructor(...a){if(a.length)super(...a);else super(ya())}static now(){return ya()}}})()`});

  const evaluar = async (expresion) => {
    const r = await cdp('Runtime.evaluate', {expression: expresion, awaitPromise: true, returnByValue: true});
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description?.split('\n')[0] || r.exceptionDetails.text);
    return r.result.value;
  };
  const hasta = async (expresion, ms = 10000) => {
    for (let i = 0; i < ms / 100; i++) {
      if (await evaluar(expresion)) return true;
      await new Promise(r => setTimeout(r, 100));
    }
    return false;
  };
  const abrir = async (destino, lista) => {
    const cargada = new Promise(ok => oyentes.push(m => { if (m.method === 'Page.loadEventFired') ok(); }));
    await cdp('Page.navigate', {url: destino});
    await cargada; await new Promise(r => setTimeout(r, 200));
    if (lista && !await hasta(lista)) errores.push(`[${vista}] la página no termina de cargar`);
  };
  const LISTA = OP.conectado ? 'document.body.dataset.lista === "1"' : null;

  const VISTAS = [['escritorio', {width: 1280, height: 900, deviceScaleFactor: 1, mobile: false}, false],
                  ['móvil', {width: 375, height: 812, deviceScaleFactor: 2, mobile: true}, false],
                  ['escritorio oscuro', {width: 1280, height: 900, deviceScaleFactor: 1, mobile: false}, true]];
  if (OP.conectado) VISTAS.push(['móvil oscuro', {width: 375, height: 812, deviceScaleFactor: 2, mobile: true}, true]);
  for (const [nombre, medidas, oscuro] of VISTAS) {
    vista = nombre; paso = `cargando la página (${nombre})`;
    await cdp('Emulation.setDeviceMetricsOverride', medidas);
    await abrir(url, LISTA);
    paso = `pulsando las pestañas (${nombre})`;
    const guion = await evaluar(`!!document.getElementById('garmin-snapshot')`) ? EN_PAGINA_REACT : EN_PAGINA;
    const r = await cdp('Runtime.evaluate', {expression: `(${guion.toString()})(${medidas.width}, ${oscuro}, ${PAUSA_MS})`, awaitPromise: true, returnByValue: true});
    if (r.exceptionDetails) { errores.push(`[${nombre}] la comprobación falló dentro de la página: ${r.exceptionDetails.exception?.description?.split('\n')[0] || r.exceptionDetails.text}`); continue; }
    const res = r.result.value;
    if (res.pestanas.length !== 10) errores.push(`[${nombre}] tiene que haber 10 pestañas en #tabs y hay ${res.pestanas.length}`);
    for (const p of res.pestanas) {
      const q = `[${nombre}] pestaña «${p.nombre}»`;
      if (!p.visible) errores.push(`${q}: no se ve al pulsarla`);
      else if (p.largo < MIN_TEXTO) errores.push(`${q}: casi vacía (${p.largo} caracteres)`);
      if (p.raro) errores.push(`${q}: texto con un valor sin definir: «…${p.raro}…»`);
      if (p.scrollX && (medidas.mobile || OP.conectado)) errores.push(`${q}: tiene scroll horizontal${medidas.mobile ? ' en móvil' : ''}`);
      if (p.vacios.length) errores.push(`${q}: contenedor vacío (¿gráfica sin dibujar?): ${p.vacios.map(x => '#' + x).join(', ')}`);
    }
    if (res.tema && !(res.tema.fondo < 0.3 && res.tema.texto > 0.6))
      errores.push(`[${nombre}] el tema oscuro no se aplica: fondo ${res.tema.fondo.toFixed(2)}, texto ${res.tema.texto.toFixed(2)} (se espera fondo < 0,3 y texto > 0,6)`);
    // El frontend conectado sincroniza por la API (T028); la página suelta no puede
    if (res.sincro && !OP.conectado) errores.push(`[${nombre}] el botón «Sincronizar con Garmin» se ve fuera del programa local`);
    if (!res.sincro && OP.conectado) errores.push(`[${nombre}] falta el botón «Sincronizar con Garmin»`);
    if (!res.ficha) avisos.push(`[${nombre}] no se ha podido abrir ninguna ficha del calendario`);
    else {
      if (!res.ficha.abierta) errores.push(`[${nombre}] la ficha del ${res.ficha.dia} no se abre`);
      else if (!res.ficha.queHacer) errores.push(`[${nombre}] la ficha del ${res.ficha.dia} no tiene «Qué hacer»`);
      if (res.ficha.raro) errores.push(`[${nombre}] la ficha del ${res.ficha.dia} tiene un valor sin definir: «…${res.ficha.raro}…»`);
    }
    resumen.pestanas = res.pestanas.length;
    resumen.vistas.push(nombre);
  }
  if (OP.conectado) {
    resumen.hechos = [];
    const escritorio = VISTAS[0][1];
    await cdp('Emulation.setDeviceMetricsOverride', escritorio);
    if (OP.referencia) {  // SC-004: mismos textos que la página de siempre
      vista = 'comparación'; paso = 'comparando con la página de siempre';
      await abrir(url, LISTA);
      const nuevo = await evaluar(`(${TEXTOS.toString()})(${PAUSA_MS})`);
      await abrir(OP.referencia, 'typeof setTab === "function"');
      const antes = await evaluar(`(${TEXTOS.toString()})(${PAUSA_MS})`);
      const distintas = Object.keys(antes).filter(t => antes[t] !== nuevo[t]);
      for (const t of distintas) errores.push(`[comparación] la pestaña «${t}» no dice lo mismo que la página de siempre`);
      if (!distintas.length) resumen.hechos.push(`${Object.keys(antes).length} pestañas con el mismo texto que la página de siempre`);
    }
    vista = 'notas y comidas'; paso = 'probando notas y comidas';
    await abrir(url, LISTA);
    const fallos = await evaluar(`(${APUNTES.toString()})()`);
    fallos.forEach(f => errores.push(`[${vista}] ${f}`));
    if (!fallos.length) resumen.hechos.push('notas: crear, cambiar y borrar; comidas: apuntar y borrar');

    vista = 'sincronizar'; paso = 'pulsando el botón de sincronizar';
    await abrir(url, LISTA);
    await evaluar(`document.getElementById('sincro').click()`);
    if (await hasta(`document.getElementById('sincmsg').textContent.startsWith('Sincronizado') && !document.getElementById('sincro').disabled`))
      resumen.hechos.push('el botón sincroniza por la API y enseña los recuentos');
    else errores.push(`[${vista}] el botón no termina de sincronizar`);

    // SC-008: la API deja de responder con la página abierta
    vista = 'API caída'; paso = 'cortando la API';
    await abrir(url, LISTA);
    esperados = true;
    await cdp('Network.enable');
    await cdp('Network.setBlockedURLs', {urls: ['*/api/v1/*']});
    await evaluar(`document.querySelector('#tabs > button[data-t="rs"]').click()`);
    const conserva = await hasta(`document.body.innerText.includes('Se muestran los ultimos disponibles') && document.getElementById('rs').innerText.length > ${MIN_TEXTO}`);
    if (conserva) resumen.hechos.push('si la API cae con la página abierta, avisa y conserva lo que había');
    else errores.push(`[${vista}] no avisa o pierde los datos que ya enseñaba`);
    await cdp('Network.setBlockedURLs', {urls: []});
    if (OP.sinApi) {  // y al abrirla sin programa
      await abrir(OP.sinApi);
      const avisa = await hasta(`document.getElementById('hoy').innerText.includes('No responde el programa del dashboard')`);
      const filtra = await evaluar(`/postgres|password|token|Traceback/i.test(document.body.innerText)`);
      if (avisa && !filtra) resumen.hechos.push('sin API al abrir, lo explica sin detalles internos');
      else errores.push(`[${vista}] al abrir sin API no lo explica bien`);
    }
    esperados = false;
  }
  paso = 'cerrando el navegador';
  try { await cdp('Browser.close'); } catch (e) { /* el proceso lo cierra comprobar.py */ }
  fin(errores.length ? 1 : 0);
}

principal().catch(e => { errores.push(`${paso}: ${e.message}`); fin(1); });
