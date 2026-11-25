/* Comportamiento móvil del dashboard (web y APK): navegación inferior, tablas desplazables, gráficos al ancho real
   con exploración táctil y botón "atrás" de Android. build_dashboard.py lo incrusta en dashboard.html. */
(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); };
  var tabs = $("#tabs");
  if (!tabs) return;

  var ICONS = {
    hoy: '<path d="M3 11.5 12 4l9 7.5"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    rs: '<rect x="5" y="4.5" width="14" height="16.5" rx="2.5"/><path d="M9 3h6v3H9z"/><path d="M8.5 12.5l2 2 4-4"/><path d="M8.5 17.5h7"/>',
    ag: '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1.2"/><circle cx="4.5" cy="12" r="1.2"/><circle cx="4.5" cy="18" r="1.2"/>',
    rd: '<path d="M3 17l5-6 4 3 6-8"/><path d="M15 6h3v3"/><path d="M3 21h18"/>',
    ls: '<circle cx="13.5" cy="4.5" r="1.8"/><path d="M9 21l2.5-6 3 2.5V22"/><path d="M6.5 12.5 9 9l4 1 2.5 3.5 3-1"/><path d="M11.5 15 13 10"/>',
    pl: '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="M8 14h2M12 14h2M8 17h2"/>',
    nu: '<path d="M12 8c-1.5-3-6-3-6.5 1.5C5 14 8 20 10 20c1 0 1.2-.6 2-.6s1 .6 2 .6c2 0 5-6 4.5-10.5C18 5 13.5 5 12 8z"/><path d="M12 8c0-2 1-3.5 3-4"/>'
  };
  var SHORT = { rd: "Forma", ls: "Actividad" };

  // ---- Navegación inferior construida a partir de las pestañas originales ----
  var nav = document.createElement("nav");
  nav.id = "bnav";
  nav.setAttribute("aria-label", "Secciones");
  Array.prototype.forEach.call(tabs.querySelectorAll("button"), function (orig) {
    var t = orig.dataset.t, b = document.createElement("button");
    b.type = "button";
    b.dataset.t = t;
    b.innerHTML = '<span class="ic"><svg viewBox="0 0 24 24" aria-hidden="true">' + (ICONS[t] || "") +
      '</svg></span><span class="lb">' + (SHORT[t] || orig.textContent) + "</span>";
    b.onclick = function () {
      if (orig.classList.contains("on")) { window.scrollTo({ top: 0, behavior: "smooth" }); return; }
      orig.click();
      window.scrollTo(0, 0);
    };
    nav.appendChild(b);
  });
  document.body.appendChild(nav);

  function syncNav() {
    var cur = tabs.querySelector("button.on");
    Array.prototype.forEach.call(nav.children, function (b) {
      var on = cur && b.dataset.t === cur.dataset.t;
      b.classList.toggle("on", !!on);
      if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
  }
  new MutationObserver(syncNav).observe(tabs, { subtree: true, attributes: true, attributeFilter: ["class"] });
  syncNav();

  // ---- Iconos en los enlaces del navbar (spec 0026): se ven en el menú desplegado con ☰ ----
  Array.prototype.forEach.call(tabs.querySelectorAll("button"), function (b) {
    if (b.querySelector(".ti")) return;
    b.innerHTML = '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true">' + (ICONS[b.dataset.t] || "") +
      '</svg><span>' + b.textContent + "</span>";
  });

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
      var bh = ch * d[1] / mx, x = p + i * bw, gap = Math.min(bw * 0.22, 6), r = Math.min(4, (bw - gap) / 2);
      s += '<rect class="bx" data-i="' + i + '" x="' + (x + gap / 2).toFixed(1) + '" y="' + (top + ch - bh).toFixed(1) +
        '" width="' + Math.max(1, bw - gap).toFixed(1) + '" height="' + Math.max(bh, 0).toFixed(1) + '" rx="' + r.toFixed(1) +
        '" fill="' + (colors ? colors[i] : color) + '"/>';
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
    el.innerHTML = s + "</svg>";
    var svg = el.firstChild, rs = svg.querySelectorAll("rect.bx");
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
    // Etiqueta central en el eje X para orientarse (el original solo pone extremos)
    var o2 = o, p = 38, x0 = xs[0], x1 = xs[xs.length - 1];
    if (xs.length > 2 && o2.W >= 260 && o2.xfmt) {
      var t = document.createElementNS("http://www.w3.org/2000/svg", "text");
      t.setAttribute("x", (p + (o2.W - p - 6) / 2).toFixed(1));
      t.setAttribute("y", o2.h - 4);
      t.setAttribute("text-anchor", "middle");
      t.textContent = o2.xfmt(x0 + (x1 - x0) / 2);
      svg.insertBefore(t, svg.querySelector("#cx"));
    }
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
