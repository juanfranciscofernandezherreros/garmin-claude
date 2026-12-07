// Comprobación del dashboard en un navegador sin ventana (spec 0016).
// Lo lanza `comprobar.py navegador`, que arranca Edge o Chrome con --remote-debugging-port y lo cierra al terminar.
// Uso: node comprobar_navegador.js <puerto> <url file:///…/dashboard.html>
// Sin dependencias: usa fetch y WebSocket de Node (v22 o superior). Imprime un JSON {errores, avisos, resumen}.

const [puerto, url] = process.argv.slice(2);
const errores = [], avisos = [], resumen = {pestanas: 0, vistas: []};
const LIMITE_MS = 120000, MIN_TEXTO = 100;
let paso = 'conectando con el navegador';

const fin = (codigo) => { process.stdout.write(JSON.stringify({errores, avisos, resumen})); process.exit(codigo); };
setTimeout(() => { errores.push(`tiempo agotado (${LIMITE_MS / 1000} s) mientras: ${paso}`); fin(1); }, LIMITE_MS).unref();

// Lo que se ejecuta dentro de la página: pulsa cada pestaña y mide lo que se ve. Devuelve datos, no texto de la página
// salvo unas pocas palabras alrededor de un valor raro.
const EN_PAGINA = async (ancho, oscuro, movil, alto) => {
  const espera = (ms) => new Promise(r => setTimeout(r, ms));
  // Dirección de arte (spec 0087, SC-001, SC-002, SC-006, SC-007 y SC-009): mide la presentación de la pestaña visible.
  // Solo devuelve recuentos, relaciones y la etiqueta.clase del peor caso: nunca textos ni valores de la página.
  const rgba = (c) => {
    if (!c || c === 'transparent') return [0, 0, 0, 0];
    const n = (c.match(/-?[\d.]+(e-?\d+)?/g) || []).map(Number);
    if (c.startsWith('color(')) return [n[0] * 255, n[1] * 255, n[2] * 255, n.length > 3 ? n[3] : 1];
    return [n[0], n[1], n[2], n.length > 3 ? n[3] : 1];
  };
  const lumR = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const mezcla = (arriba, abajo, a) => abajo.map((v, i) => arriba[i] * a + v * (1 - a));
  const fondoBase = rgba(getComputedStyle(document.body).backgroundColor);
  const fondoDe = (el) => {  // fondo real compuesto, desde el elemento hacia arriba
    const capas = [];
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const c = rgba(getComputedStyle(e).backgroundColor);
      if (c[3] > 0) { capas.push(c); if (c[3] >= 1) break; }
    }
    let base = fondoBase.slice(0, 3);
    for (let i = capas.length - 1; i >= 0; i--) base = mezcla(capas[i], base, capas[i][3]);
    return base;
  };
  const opacidad = (el) => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
  const quien = (e) => (e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : '') + (e.id ? '#' + e.id : '')).slice(0, 40);
  const visibleEn = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  const diseno = (raiz) => {
    const d = {aa: 0, peor: null, peorEn: '', pequenos: 0, menorTam: null, menorEn: '', tamanos: [], tactiles: 0, tactilEn: '', scrollInterior: 0, scrollEn: '', tablasX: 0, graficos: 0, graficoEn: '', emojis: 0, emojiEn: '', ingles: 0, inglesEn: ''};
    const tam = new Set();
    const zonas = [raiz, document.querySelector('header.topbar'), document.querySelector('nav.barra')].filter(Boolean);
    for (const z of zonas) for (const e of z.querySelectorAll('*')) {
      const propio = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      if (!propio || !visibleEn(e) || e.closest('[aria-hidden="true"],[disabled]')) continue;
      const cs = getComputedStyle(e), svgT = e instanceof SVGElement;
      let px = parseFloat(cs.fontSize);
      if (svgT) { const m = e.ownerSVGElement && e.ownerSVGElement.getScreenCTM(); if (m) px *= m.a; }
      px = Math.round(px * 2) / 2;
      if (!svgT) tam.add(px);
      if (px < 12) { d.pequenos++; if (d.menorTam === null || px < d.menorTam) { d.menorTam = px; d.menorEn = quien(e); } }
      const op = opacidad(e);
      if (op < 0.5) continue;  // atenuado a propósito (día fuera de mes, elemento inactivo): WCAG lo exime
      const fg = rgba(svgT ? cs.fill : cs.color), bg = fondoDe(svgT ? e.ownerSVGElement : e);
      const f = mezcla(mezcla(fg, bg, fg[3]), bg, op);
      const [a, b] = [lumR(f), lumR(bg)], cr = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
      const grande = px >= 24 || (px >= 18.5 && +cs.fontWeight >= 700);
      if (cr < (grande ? 3 : 4.5) - 0.005) { d.aa++; if (d.peor === null || cr < d.peor) { d.peor = Math.round(cr * 100) / 100; d.peorEn = quien(e); } }
    }
    d.tamanos = [...tam].sort((x, y) => x - y);
    if (movil) {
      const ctl = raiz.querySelectorAll('button,a[href],a[onclick],select,input,textarea,summary,[onclick],[role="button"],.cc[data-k]');
      for (const e of ctl) {
        if (!visibleEn(e) || e.closest('[disabled]')) continue;
        // Enlace dentro de un texto corrido: WCAG 2.5.8 lo exime (el texto del párrafo marca su tamaño)
        if (e.tagName === 'A' && getComputedStyle(e).display === 'inline' && [...e.parentElement.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 2)) continue;
        const r = e.getBoundingClientRect();
        if (Math.min(r.width, r.height) < 43.5) { d.tactiles++; if (!d.tactilEn) d.tactilEn = `${quien(e)} ${Math.round(r.width)}×${Math.round(r.height)}`; }
      }
    }
    for (const e of raiz.querySelectorAll('*')) {
      if (!visibleEn(e)) continue;
      const cs = getComputedStyle(e);
      if (/(auto|scroll)/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 4) { d.scrollInterior++; if (!d.scrollEn) d.scrollEn = quien(e); }
      if (movil && /(auto|scroll)/.test(cs.overflowX) && e.scrollWidth > e.clientWidth + 4 && e.querySelector('table')) d.tablasX++;
    }
    // Emojis como icono (spec 0087, FR-013): ninguno en lo que pinta la interfaz; las notas del usuario no cuentan
    const tw = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) {
      const n = tw.currentNode, pe = n.parentElement;
      if (!pe || pe.closest('script,style,textarea,.nt') || !visibleEn(pe)) continue;
      const m = n.nodeValue.match(/\p{Extended_Pictographic}/gu);
      if (m) { d.emojis += m.length; if (!d.emojiEn) d.emojiEn = `${m[0]} en ${quien(pe)}`; }
      // Tipos de actividad en inglés (FR-014): las claves de Garmin no deben verse; todo pasa por ti() de ui/tipos.js
      const en = n.nodeValue.match(/\b(running|treadmill|strength|cycling|walking|hiking|swimming|rowing|breathwork|elliptical|indoor|stair)\b/i);
      if (en) { d.ingles++; if (!d.inglesEn) d.inglesEn = `«${en[0]}» en ${quien(pe)}`; }
    }
    // Gráficos (spec 0087, FR-004 a FR-007): descripción accesible, leyenda con varias series y eje derecho rotulado
    for (const g of raiz.querySelectorAll('svg')) {
      const r = g.getBoundingClientRect();
      if (r.width < 120 || r.height < 60 || g.getAttribute('aria-hidden') === 'true' || !visibleEn(g)) continue;
      const ley = [...g.parentElement.querySelectorAll(':scope > .sm')].map(x => x.textContent).join(' ');
      const series = g.querySelectorAll('path[stroke]:not([stroke^="var"])').length;
      const vb = (g.getAttribute('viewBox') || '').split(/\s+/).map(Number), W = vb[2] || r.width, H = vb[3] || r.height;
      const derecho = [...g.querySelectorAll('text[text-anchor="start"]')].some(t => +t.getAttribute('x') > W * 0.8 && +t.getAttribute('y') < H - 12);
      let fallo = '';
      if (g.getAttribute('role') !== 'img' || !g.getAttribute('aria-label')) fallo = 'sin descripción';
      else if (series > 1 && !ley) fallo = 'varias series sin leyenda';
      else if (derecho && !/eje derecho/.test(ley)) fallo = 'eje derecho sin rotular en la leyenda';
      if (fallo) { d.graficos++; if (!d.graficoEn) d.graficoEn = `${quien(g.parentElement)}: ${fallo}`; }
    }
    return d;
  };
  const fijos = () => {  // altura en pantalla de lo fijo, con la página desplazada (lo sticky solo se pega al bajar)
    let h = 0;
    for (const e of document.querySelectorAll('body *')) {
      const cs = getComputedStyle(e);
      if (!['fixed', 'sticky'].includes(cs.position) || !visibleEn(e) || cs.display === 'none') continue;
      if (e.matches('#sincro,#sincmsg,#tip,#dr,#dr *,.cmpbar') || e.parentElement.closest('header.topbar,nav.barra')) continue;
      const r = e.getBoundingClientRect(), dentro = Math.max(0, Math.min(r.bottom, alto) - Math.max(r.top, 0));
      h += dentro;
    }
    return Math.round(h);
  };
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
    const id = b.dataset.t; b.click(); await espera(120);
    const el = document.getElementById(id);
    const visible = !!el && el.offsetParent !== null;
    const texto = visible ? el.innerText : '';
    const m = texto.match(MALO);
    // Contenedores con id dentro de una tarjeta que se han quedado vacíos: gráficas sin dibujar (spec 0020)
    // Solo div: dentro de los SVG hay elementos con id vacíos a propósito (p. ej. la línea de la cruz, #cx)
    const vacios = visible ? [...el.querySelectorAll('.card div[id]')].filter(x => !x.innerHTML.trim()).map(x => x.id) : [];
    out.pestanas.push({id, nombre: b.textContent.trim(), visible, largo: texto.trim().length, vacios,
      raro: m ? contexto(texto, m) : null,
      // Se compara con el ancho fijo de la vista: en móvil, si algo desborda, el navegador amplía innerWidth
      scrollX: document.documentElement.scrollWidth > ancho + 1,
      diseno: visible ? diseno(el) : null,
      fijos: visible ? (scrollTo(0, 600), await espera(30), fijos()) : 0});
    scrollTo(0, 0);
  }
  // Ficha del día: desde el calendario de la pestaña Plan, hoy o el primer día con plan del mes
  const plan = botones.find(b => b.dataset.t === 'pl');
  if (plan) {
    plan.click(); await espera(120);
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

  let vista = '';
  oyentes.push((m) => {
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

  // Spec 0087: la matriz de diseño cubre los dos temas en los dos anchos
  const VISTAS = [['escritorio', {width: 1280, height: 900, deviceScaleFactor: 1, mobile: false}, false],
                  ['móvil', {width: 375, height: 812, deviceScaleFactor: 2, mobile: true}, false],
                  ['escritorio oscuro', {width: 1280, height: 900, deviceScaleFactor: 1, mobile: false}, true],
                  ['móvil oscuro', {width: 375, height: 812, deviceScaleFactor: 2, mobile: true}, true]];
  const tamanos = new Set();
  for (const [nombre, medidas, oscuro] of VISTAS) {
    vista = nombre; paso = `cargando la página (${nombre})`;
    await cdp('Emulation.setDeviceMetricsOverride', medidas);
    const cargada = new Promise(ok => oyentes.push(m => { if (m.method === 'Page.loadEventFired') ok(); }));
    await cdp('Page.navigate', {url});
    await cargada; await new Promise(r => setTimeout(r, 200));
    paso = `pulsando las pestañas (${nombre})`;
    const r = await cdp('Runtime.evaluate', {expression: `(${EN_PAGINA.toString()})(${medidas.width}, ${oscuro}, ${medidas.mobile}, ${medidas.height})`, awaitPromise: true, returnByValue: true});
    if (r.exceptionDetails) { errores.push(`[${nombre}] la comprobación falló dentro de la página: ${r.exceptionDetails.exception?.description?.split('\n')[0] || r.exceptionDetails.text}`); continue; }
    const res = r.result.value;
    if (!res.pestanas.length) errores.push(`[${nombre}] no se encuentran las pestañas (#tabs)`);
    for (const p of res.pestanas) {
      const q = `[${nombre}] pestaña «${p.nombre}»`;
      if (!p.visible) errores.push(`${q}: no se ve al pulsarla`);
      else if (p.largo < MIN_TEXTO) errores.push(`${q}: casi vacía (${p.largo} caracteres)`);
      if (p.raro) errores.push(`${q}: texto con un valor sin definir: «…${p.raro}…»`);
      if (p.scrollX && medidas.mobile) errores.push(`${q}: tiene scroll horizontal en móvil`);
      if (p.vacios.length) errores.push(`${q}: contenedor vacío (¿gráfica sin dibujar?): ${p.vacios.map(x => '#' + x).join(', ')}`);
      // Dirección de arte (spec 0087): recuentos y el peor caso, sin textos de la página
      const d = p.diseno;
      if (!d) continue;
      d.tamanos.forEach(t => tamanos.add(t));
      const coma = (v) => String(v).replace('.', ',');
      if (d.aa) errores.push(`${q}: ${d.aa} texto(s) por debajo de WCAG AA (peor ${coma(d.peor)}:1 en ${d.peorEn})`);
      if (d.pequenos) errores.push(`${q}: ${d.pequenos} texto(s) de menos de 12 px (el menor, ${coma(d.menorTam)} px en ${d.menorEn})`);
      if (d.ingles) errores.push(`${q}: ${d.ingles} texto(s) con tipos de actividad en inglés (${d.inglesEn})`);
      if (d.emojis) errores.push(`${q}: ${d.emojis} emoji(s) usados como icono (${d.emojiEn})`);
      if (d.graficos) errores.push(`${q}: ${d.graficos} gráfico(s) mal rotulados (${d.graficoEn})`);
      if (d.scrollInterior) errores.push(`${q}: ${d.scrollInterior} elemento(s) con scroll vertical interior (${d.scrollEn})`);
      if (medidas.mobile) {
        if (d.tablasX) errores.push(`${q}: ${d.tablasX} tabla(s) con scroll horizontal en móvil`);
        if (d.tactiles) errores.push(`${q}: ${d.tactiles} control(es) con zona táctil menor de 44 px (p. ej. ${d.tactilEn})`);
        if (p.fijos > medidas.height * 0.15) errores.push(`${q}: lo fijo ocupa ${p.fijos} px, más del 15 % de la pantalla`);
      }
    }
    if (res.tema && !(res.tema.fondo < 0.3 && res.tema.texto > 0.6))
      errores.push(`[${nombre}] el tema oscuro no se aplica: fondo ${res.tema.fondo.toFixed(2)}, texto ${res.tema.texto.toFixed(2)} (se espera fondo < 0,3 y texto > 0,6)`);
    if (res.sincro) errores.push(`[${nombre}] el botón «Sincronizar con Garmin» se ve fuera del programa local`);
    if (!res.ficha) avisos.push(`[${nombre}] no se ha podido abrir ninguna ficha del calendario`);
    else {
      if (!res.ficha.abierta) errores.push(`[${nombre}] la ficha del ${res.ficha.dia} no se abre`);
      else if (!res.ficha.queHacer) errores.push(`[${nombre}] la ficha del ${res.ficha.dia} no tiene «Qué hacer»`);
      if (res.ficha.raro) errores.push(`[${nombre}] la ficha del ${res.ficha.dia} tiene un valor sin definir: «…${res.ficha.raro}…»`);
    }
    resumen.pestanas = res.pestanas.length;
    resumen.vistas.push(nombre);
  }
  // SC-002: escala tipográfica cerrada, como mucho 6 tamaños en el texto HTML (los gráficos ya se miden aparte)
  resumen.tamanos = [...tamanos].sort((a, b) => a - b);
  if (tamanos.size > 6) errores.push(`la página usa ${tamanos.size} tamaños de letra distintos (como mucho 6): ${resumen.tamanos.join(', ')} px`);
  paso = 'cerrando el navegador';
  try { await cdp('Browser.close'); } catch (e) { /* el proceso lo cierra comprobar.py */ }
  fin(errores.length ? 1 : 0);
}

principal().catch(e => { errores.push(`${paso}: ${e.message}`); fin(1); });
