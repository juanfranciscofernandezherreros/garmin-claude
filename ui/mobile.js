/* Comportamiento móvil del dashboard (web y APK): tablas desplazables, gráficos al ancho real
   con exploración táctil y botón "atrás" de Android. build_dashboard.py lo incrusta en dashboard.html. */
(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); };
  var tabs = $("#tabs");
  if (!tabs) return;

  // ---- Tablas anchas: envolver en un contenedor con scroll horizontal ----
  function onScrollTw(e) {
    var w = e.currentTarget;
    w.classList.toggle("end", w.scrollLeft + w.clientWidth >= w.scrollWidth - 2);
  }
  function wrapTables(root) {
    Array.prototype.forEach.call((root || document).querySelectorAll("table"), function (t) {
      if (t.parentElement.classList.contains("tw")) return;
      var w = document.createElement("div");
      w.className = "tw";
      t.parentNode.insertBefore(w, t);
      w.appendChild(t);
      w.addEventListener("scroll", onScrollTw, { passive: true });
      if (w.scrollWidth <= w.clientWidth + 2) w.classList.add("end");
    });
  }
  var pending = false;
  new MutationObserver(function () {
    if (pending) return;
    pending = true;
    requestAnimationFrame(function () { pending = false; wrapTables(); });
  }).observe(document.body, { childList: true, subtree: true });
  wrapTables();

  // ======================================================================
  // GRÁFICOS: dibujados al ancho real de la pantalla (texto legible),
  // etiquetas sin solaparse y exploración con el dedo.
  // ======================================================================
  var origLine = window.line, origOpenAct = window.openAct;

  // Ancho útil del contenedor; si aún está oculto (detalle de actividad), se estima.
  function chartW(el) {
    var w = el && el.clientWidth;
    if (w) return w;
    var card = el && el.closest && el.closest(".card");
    return Math.max(240, Math.min(window.innerWidth, 1180) - 28 - (card ? 32 : 0));
  }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }

  // Gráfico de barras (sustituye a bars() del dashboard, mismos parámetros).
  function bars(el, data, o) {
    o = o || {};
    var fmt = o.fmt || function (v) { return v; }, color = o.color || "var(--ac)", colors = o.colors;
    var n = data.length;
    if (!n) { el.innerHTML = '<div class="empty">Sin datos</div>'; return; }
    var W = chartW(el), h = Math.max(150, Math.min(o.h || 190, 200));
    var mx = Math.max.apply(null, [1e-9].concat(data.map(function (d) { return d[1]; }))), nt = 3, tf = o.tfmt || fmt;
    // Spec 0087 (FR-005): una barra atípica (más del doble del percentil 90) no fija la escala; se corta arriba y se señala
    var orden = data.map(function (d) { return d[1]; }).sort(function (a, b) { return a - b; }), q90 = orden[Math.floor((n - 1) * 0.9)];
    var corte = n >= 12 && q90 > 0 && mx > 2 * q90 ? q90 * 1.3 : null;
    if (corte) mx = corte;
    // o.paso: pasos posibles del eje (p. ej. [1, 2, 3] horas); sube al múltiplo siguiente con ≤ 4 intervalos (spec 0017)
    if (o.paso) {
      var st = o.paso.filter(function (s) { return Math.ceil(mx / s) <= 4; })[0] || o.paso[o.paso.length - 1];
      nt = Math.max(1, Math.ceil(mx / st)); mx = nt * st;
    }
    var ticks = []; for (var k = 0; k <= nt; k++) ticks.push(tf(mx * k / nt));
    // Etiquetas del eje Y sin unidades largas para ganar espacio ("16.221 pasos" -> "16.221")
    var yl = ticks.map(function (t) { return String(t).replace(/\s*(pasos|kcal)$/, ""); });
    var p = Math.max(26, Math.max.apply(null, yl.map(function (t) { return t.length; })) * 6.2 + 8);
    var top = 10, bottom = 22, ch = h - top - bottom, bw = (W - p) / n;
    var s = '<svg class="chx" viewBox="0 0 ' + W + " " + h + '" width="' + W + '" height="' + h + '">';
    for (var i = 0; i <= nt; i++) {
      var y = top + ch * (1 - i / nt);
      s += '<line x1="' + p + '" x2="' + W + '" y1="' + y + '" y2="' + y + '" stroke="var(--bd)"' + (i ? ' stroke-dasharray="3 3"' : "") + "/>" +
        '<text x="' + (p - 6) + '" y="' + (y + 4) + '" text-anchor="end">' + esc(yl[i]) + "</text>";
    }
    var every = Math.max(1, Math.ceil(n / Math.max(2, Math.floor((W - p) / 44))));
    data.forEach(function (d, i) {
      var bh = ch * Math.min(d[1], mx) / mx, x = p + i * bw, gap = Math.min(bw * 0.22, 6), r = Math.min(4, (bw - gap) / 2);
      s += '<rect class="bx" data-i="' + i + '" x="' + (x + gap / 2).toFixed(1) + '" y="' + (top + ch - bh).toFixed(1) +
        '" width="' + Math.max(1, bw - gap).toFixed(1) + '" height="' + Math.max(bh, 0).toFixed(1) + '" rx="' + r.toFixed(1) +
        '" fill="' + (colors ? colors[i] : color) + '"/>';
      if (d[1] > mx) s += '<path d="M' + (x + bw / 2 - 5).toFixed(1) + " " + (top + 6) + "l5 -6l5 6" + '" fill="none" stroke="var(--card)" stroke-width="2"/>';
      // Etiquetas X espaciadas según el ancho; siempre se muestra la última
      if ((n - 1 - i) % every === 0) {
        var lab = String(d[2] || d[0]), half = lab.length * 3.2, cx = x + bw / 2, anc = "middle";
        if (cx + half > W) { cx = W; anc = "end"; } // no salirse por la derecha
        s += '<text x="' + cx.toFixed(1) + '" y="' + (h - 6) + '" text-anchor="' + anc + '">' + esc(lab) + "</text>";
      }
    });
    // Franja invisible por columna: más fácil de tocar que barras finas
    data.forEach(function (d, i) {
      s += '<rect class="hit" data-i="' + i + '" x="' + (p + i * bw).toFixed(1) + '" y="0" width="' + bw.toFixed(1) + '" height="' + (h - bottom) + '" fill="transparent"/>';
    });
    var nf = data.filter(function (d) { return d[1] > mx; }).length;
    if (nf) s += '<text x="' + W + '" y="9" text-anchor="end">' + nf + (nf > 1 ? " barras cortadas" : " barra cortada") + " (∧): valor en el detalle</text>";
    el.innerHTML = s + "</svg>";
    var svg = el.firstChild, rs = svg.querySelectorAll("rect.bx");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", o.desc || ("Gráfico de barras con " + n + " valores, de " + (data[0][3] || data[0][0]) + " a " + (data[n - 1][3] || data[n - 1][0])));
    function sel(i) { Array.prototype.forEach.call(rs, function (r) { r.style.opacity = i == null || +r.dataset.i === i ? 1 : 0.45; }); }
    Array.prototype.forEach.call(svg.querySelectorAll("rect.hit"), function (r) {
      var d = data[+r.dataset.i];
      r.onmousemove = function (e) { sel(+r.dataset.i); window.tipOn(e, "<b>" + (d[3] || d[0]) + "</b><br>" + fmt(d[1])); };
    });
    svg.onmouseleave = function () { sel(null); window.tipOff(); };
  }

  // Línea: mismo código del dashboard, pero al ancho real y con altura proporcionada.
  function line(el, xs, sers, o) {
    o = Object.assign({}, o || {});
    o.W = chartW(el);
    o.h = Math.max(130, Math.min(o.h || 150, Math.round(o.W * 0.55)));
    origLine(el, xs, sers, o);
    var svg = el.querySelector("svg");
    if (!svg) return;
    svg.classList.add("chx");
    // La etiqueta central del eje X ya la pone line() (spec 0087)
    // Último punto destacado
    var dots = svg.querySelectorAll("circle");
    if (dots.length) { var last = dots[dots.length - 1]; last.setAttribute("r", 4.5); last.setAttribute("stroke", "var(--card)"); last.setAttribute("stroke-width", 2); }
  }

  if (typeof window.bars === "function" && typeof origLine === "function") {
    window.bars = bars;
    window.line = line;
  }

  // Detalle de actividad: se dibuja oculto (chartW estima el ancho); se recuerda para redibujar al girar.
  if (typeof origOpenAct === "function") {
    window.openAct = function (id) {
      origOpenAct(id);
      window.lastActId = id;
    };
  }

  // Calendario de actividad (#g3): celdas de tamaño táctil y scroll horizontal hasta hoy.
  function fixCalendar() {
    var g = document.getElementById("g3"), svg = g && g.querySelector("svg");
    if (!svg || svg.dataset.fix) return;
    svg.dataset.fix = 1;
    svg.classList.add("chx", "cal");
    var vb = svg.viewBox.baseVal, cell = svg.querySelector("rect[data-k]");
    var cs = cell ? +cell.getAttribute("width") : 14;
    var scale = 18 / cs, w = Math.round(vb.width * scale);
    if (w <= g.clientWidth) return;
    svg.style.width = w + "px";
    svg.style.maxWidth = "none";
    g.classList.add("hs");
    g.scrollLeft = g.scrollWidth; // empezar mostrando las semanas más recientes
  }

  // ---- Tocar y arrastrar para explorar valores ----
  var tipEl = document.getElementById("tip"), hideT;
  function placeTip(x, y) {
    if (!tipEl || tipEl.style.display !== "block") return;
    var w = tipEl.offsetWidth, hgt = tipEl.offsetHeight;
    tipEl.style.left = Math.max(8, Math.min(x - w / 2, window.innerWidth - w - 8)) + "px";
    var top = y - hgt - 28;
    tipEl.style.top = (top < 64 ? y + 28 : top) + "px";
  }
  function feed(e) {
    var t = document.elementFromPoint(e.clientX, e.clientY);
    if (!t || !t.closest("svg.chx, #g3 svg")) return;
    t.dispatchEvent(new MouseEvent("mousemove", { clientX: e.clientX, clientY: e.clientY, bubbles: true }));
    placeTip(e.clientX, e.clientY);
  }
  function endTouch(svg) {
    clearTimeout(hideT);
    hideT = setTimeout(function () {
      if (svg) svg.dispatchEvent(new MouseEvent("mouseleave"));
      Array.prototype.forEach.call(document.querySelectorAll(".hov"), function (h) { h.dispatchEvent(new MouseEvent("mouseleave")); });
      if (window.tipOff) window.tipOff();
    }, 1800);
  }
  var active = null;
  document.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "mouse") return;
    var svg = e.target.closest && e.target.closest("svg.chx");
    if (!svg || svg.classList.contains("cal")) return; // el calendario usa toque normal (abre la actividad)
    active = svg; clearTimeout(hideT); feed(e);
  }, { passive: true });
  document.addEventListener("pointermove", function (e) { if (active && e.pointerType !== "mouse") feed(e); }, { passive: true });
  ["pointerup", "pointercancel"].forEach(function (ev) {
    document.addEventListener(ev, function () { if (active) { endTouch(active); active = null; } }, { passive: true });
  });
  window.addEventListener("scroll", function () { if (!active && window.tipOff) window.tipOff(); }, { passive: true });

  // Redibujar al girar el móvil / cambiar tamaño
  var rz, lastW = window.innerWidth;
  window.addEventListener("resize", function () {
    if (window.innerWidth === lastW) return;
    lastW = window.innerWidth;
    clearTimeout(rz);
    rz = setTimeout(function () {
      if (typeof window.setTab === "function") window.setTab();
      var d = document.getElementById("dr");
      if (d && d.style.display === "block" && window.lastActId != null) { var y = document.getElementById("drc").scrollTop; origOpenAct(window.lastActId); document.getElementById("drc").scrollTop = y; }
    }, 200);
  });

  new MutationObserver(function () { fixCalendar(); }).observe(document.body, { childList: true, subtree: true });

  // Redibujar la pestaña inicial con los nuevos gráficos
  if (typeof window.setTab === "function") window.setTab();

  // ---- Botón "atrás" de Android ----
  function drawerOpen() { var d = $("#dr"); return d && d.style.display === "block"; }
  document.addEventListener("deviceready", function () {
    document.addEventListener("backbutton", function (e) {
      e.preventDefault();
      if (drawerOpen() && typeof window.closeAct === "function") { window.closeAct(); return; }
      var mas = $("#mas");  // menú «Más» de la barra inferior (spec 0087)
      if (mas && !mas.hidden && typeof window.masMenu === "function") { window.masMenu(false); return; }
      var temas = $("#temas");  // menú del tema (spec 0087, FR-010)
      if (temas && !temas.hidden && typeof window.temaMenu === "function") { window.temaMenu(false); return; }
      var cur = tabs.querySelector("button.on");
      if (cur && cur.dataset.t !== "hoy") { tabs.querySelector('[data-t="hoy"]').click(); window.scrollTo(0, 0); return; }
      if (navigator.app && navigator.app.exitApp) navigator.app.exitApp();
    }, false);
  }, false);

  // ---- Color de la barra del sistema acorde al tema ----
  var meta = document.createElement("meta");
  meta.name = "theme-color";
  document.head.appendChild(meta);
  function syncThemeColor() { meta.content = getComputedStyle(document.body).backgroundColor; }
  new MutationObserver(syncThemeColor).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    if (mq.addEventListener) mq.addEventListener("change", syncThemeColor);
  }
  syncThemeColor();
})();
