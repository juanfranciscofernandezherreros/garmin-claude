// Referencia visual de la web de hoy con los fixtures inventados (spec 0093, T004).
//
//   node frontend/tests/visual/capturar.cjs [carpeta]      por defecto, frontend/tests/visual/referencias
//
// Ver frontend/tests/visual/README.md. Sale con error si alguna vista da un error de consola o, en las diez
// pestañas, tiene scroll horizontal.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {conNavegador, espera} = require('../lib/navegador.cjs');

const DESTINO = path.resolve(process.argv[2] || path.join(__dirname, 'referencias'));
const TAMANOS = {movil: [375, 812], tableta: [768, 1024], escritorio: [1280, 900]};
const TEMAS = {claro: 'light', oscuro: 'dark'};
const PESTANAS = {hoy: 'hoy', rs: 'resumen', ag: 'agenda', rd: 'forma', ls: 'actividad', pl: 'plan', ar: 'articulos',
                  nu: 'nutricion', no: 'notas', ps: 'peso'};
const pulsar = (s) => `document.querySelector(${JSON.stringify(s)}).click()`;
const pestana = (t) => `document.querySelector('#tabs > button[data-t="${t}"]').click()`;
const comparar = `(()=>{${pestana('ls')};return new Promise(ok=>setTimeout(()=>{document.querySelector('#cmpb').click();ok(true)},600))})()`;
const marcar = (id) => `document.querySelector('.act[onclick="tocaAct(${id})"]').click()`;

// Vistas secundarias: nombre, pasos [acción, condición que dice que ya está] y en qué tamaños
const SECUNDARIAS = [
  // Fallo conocido de la web conectada (0093/P6): sin la primera línea, esta ficha no se abre. Es lo mismo que hace
  // vistas_service.para_pagina para la página con los datos dentro
  ['detalle-actividad', [['(Object.values(VISTAS.actividad.detalle).forEach(v=>{v.sp=v.s&&v.s.sp}),openAct(1002))', '!!document.querySelector("#dg_hr svg") && !!document.querySelector("#drc table")']]],
  ['detalle-sin-series', [['openAct(2000)', 'document.querySelector("#dr").style.display === "block"']]],
  ['ficha-sesion', [['openSession("2026-12-09")', 'document.querySelector("#dr").style.display === "block"']]],
  ['articulo', [[pestana('ar'), '!!document.querySelector("#ar [data-a]")'], [pulsar('#ar [data-a]'), '!!document.querySelector("#artv")']]],
  ['comparar-seleccion', [[comparar, '!!document.querySelector("#ls .act.cmp")'], [marcar(1003), 'true'], [marcar(1004), 'document.querySelectorAll("#ls .act.sel").length === 2']]],
  ['comparacion', [[comparar, '!!document.querySelector("#ls .act.cmp")'], [marcar(1003), 'true'], [marcar(1004), '!!document.querySelector("#cmpgo")'],
                   [pulsar('#cmpgo'), '!!document.querySelector("#cmpcp")']]],
  ['nota-edicion', [[pestana('no'), '!!document.querySelector("#no [data-ed]")'], [pulsar('#no [data-ed]'), '!!document.querySelector("#no .nota textarea")']]],
  ['comida-edicion', [[pestana('nu'), '!!document.querySelector("#cm [data-ed]")'], [pulsar('#cm [data-ed]'), '!!document.querySelector("#cm .nota textarea")']]],
  ['menu-abierto', [[pulsar('#navtg'), 'document.querySelector("header.topbar").classList.contains("open")']], ['movil', 'tableta']],
];

async function trabajo({cdp, evaluar, hasta, abrir, errores, version}) {
  fs.mkdirSync(DESTINO, {recursive: true});
  const incidencias = [], hechas = [];
  const medidas = (tamano, alto) => cdp('Emulation.setDeviceMetricsOverride',
    {width: TAMANOS[tamano][0], height: alto || TAMANOS[tamano][1], deviceScaleFactor: 1, mobile: tamano === 'movil'});
  const tema = (t) => cdp('Emulation.setEmulatedMedia',
    {features: [{name: 'prefers-color-scheme', value: TEMAS[t]}, {name: 'prefers-reduced-motion', value: 'reduce'}]});
  const quieta = () => evaluar(`(()=>{if(!document.querySelector('#quieta')){const s=document.createElement('style');s.id='quieta';
    s.textContent='*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}';document.head.append(s)}
    return new Promise(ok=>setTimeout(()=>requestAnimationFrame(()=>ok(true)),400))})()`);
  const foto = async (nombre, tamano) => {
    await quieta();
    // Con la ficha abierta se desplaza ella, no la página: se alarga la ventana hasta que cabe entera
    const alto = await evaluar(`(()=>{const d=document.querySelector('#dr'),c=document.querySelector('#drc');
      return d&&d.style.display==='block'?Math.ceil(c.scrollHeight+(c.offsetTop*2)):document.documentElement.scrollHeight})()`);
    await medidas(tamano, Math.min(Math.max(alto, TAMANOS[tamano][1]), 12000));
    await quieta();
    const {data} = await cdp('Page.captureScreenshot', {format: 'webp', quality: 70});
    fs.writeFileSync(path.join(DESTINO, `${nombre}.webp`), Buffer.from(data, 'base64'));
    await medidas(tamano);
    hechas.push(nombre);
  };
  const revisar = async (nombre, tamano, conScroll) => {
    if (conScroll && await evaluar(`document.documentElement.scrollWidth > ${TAMANOS[tamano][0] + 1}`))
      incidencias.push(`${nombre}: scroll horizontal`);
    for (const e of errores.splice(0)) incidencias.push(`${nombre}: ${e}`);
  };

  for (const tamano of Object.keys(TAMANOS)) {
    for (const t of Object.keys(TEMAS)) {
      await medidas(tamano);
      await tema(t);
      await abrir('');
      for (const [id, nombre] of Object.entries(PESTANAS)) {
        await evaluar(pestana(id));
        await hasta(`!document.querySelector('#${id}').hidden && document.querySelector('#${id}').innerText.length > 100`);
        await espera(600);  // cada pestaña vuelve a preguntar a la API y repinta
        await foto(`${nombre}-${tamano}-${t}`, tamano);
        await revisar(`${nombre}-${tamano}-${t}`, tamano, true);
      }
    }
    for (const t of Object.keys(TEMAS)) {
      await tema(t);
      for (const [nombre, pasos, solo] of SECUNDARIAS) {
        if (solo && !solo.includes(tamano)) continue;
        await medidas(tamano);
        await abrir('');
        for (const [accion, listo] of pasos) {
          await evaluar(accion);
          await hasta(listo);
          await espera(600);
        }
        await foto(`${nombre}-${tamano}-${t}`, tamano);
        await revisar(`${nombre}-${tamano}-${t}`, tamano, false);
      }
      // La base no responde: el error que da la web de hoy
      await medidas(tamano);
      await abrir('base-caida/', `document.querySelector('#hoy [role="alert"]') !== null`);
      errores.splice(0);  // el 503 que se busca queda en la consola del navegador
      await foto(`base-no-disponible-${tamano}-${t}`, tamano);
    }
  }
  console.log(`${hechas.length} capturas en ${path.relative(process.cwd(), DESTINO) || '.'} (${version})`);
  const bytes = fs.readdirSync(DESTINO).reduce((s, f) => s + fs.statSync(path.join(DESTINO, f)).size, 0);
  console.log(`  ${(bytes / 1048576).toFixed(1)} MB`);
  incidencias.forEach(i => console.log('  INCIDENCIA ' + i));
  console.log(incidencias.length ? `visual: ${incidencias.length} incidencia(s)` : 'visual: OK');
  return incidencias.length ? 1 : 0;
}

conNavegador(trabajo).then(c => process.exit(c)).catch(e => { console.log('  ERROR ' + e.message); process.exit(1); });
