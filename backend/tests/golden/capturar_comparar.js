// Captura de referencia de ui/comparar.js (spec 0089, T015, paso 10): todas las parejas de un conjunto de
// actividades sintéticas, con su resumen y su texto para Claude, y la selección.
//   node backend/tests/golden/capturar_comparar.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const codigo = ["formato.js", "tipos.js", "comparar.js"].map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const L = vm.runInNewContext(codigo + "\n;({compararActividades,resumenComparacion,textoParaClaude,marcarComparar,avisoComparar,valorComparar,fmtValorCmp,fmtDifCmp,fmtPctCmp,familiaComparar})", {});
const limpio = o => JSON.parse(JSON.stringify(o, (k, v) => (v === undefined ? null : v)));

const ACT = [
  { activityId: 1, type: "running", startTimeLocal: "2026-10-01 08:00:00", distance: 5000, duration: 1800, averageSpeed: 1000 / 360, averageHR: 150, maxHR: 170, elevationGain: 20, calories: 400 },
  { activityId: 2, type: "running", startTimeLocal: "2026-11-01 08:00:00", distance: 5000, duration: 1650, averageSpeed: 1000 / 330, averageHR: 148, maxHR: 166, elevationGain: 25, calories: 380 },
  { activityId: 3, type: "running", startTimeLocal: "2026-11-15 08:00:00", distance: 10200, duration: 3300, averageSpeed: 10200 / 3300, averageHR: 160, maxHR: 178, elevationGain: 90, calories: 800 },
  { activityId: 4, type: "running", startTimeLocal: "2026-12-05 08:00:00", distance: 5000, duration: 1800, averageSpeed: 1000 / 360, averageHR: null, maxHR: null, elevationGain: null, calories: 0 },
  { activityId: 5, type: "cycling", startTimeLocal: "2026-10-10 10:00:00", distance: 25000, duration: 3600, averageSpeed: 25000 / 3600, averageHR: 128, maxHR: 150, elevationGain: 220, calories: 500 },
  { activityId: 6, type: "cycling", startTimeLocal: "2026-11-20 10:00:00", distance: 26000, duration: 3500, averageSpeed: 26000 / 3500, averageHR: 130, maxHR: 151, elevationGain: 230, calories: 520 },
  { activityId: 7, type: "strength_training", startTimeLocal: "2026-10-02 19:00:00", distance: 0, duration: 2700, averageSpeed: null, averageHR: 110, maxHR: 130, elevationGain: null, calories: 300 },
  { activityId: 8, type: "strength_training", startTimeLocal: "2026-11-05 19:00:00", distance: 0, duration: 2400, averageSpeed: null, averageHR: 120, maxHR: 138, elevationGain: null, calories: 280 },
  { activityId: 9, type: "trail_running", startTimeLocal: "2026-10-20 09:00:00", distance: 8000, duration: 3600, averageSpeed: 2.2, averageHR: 155, maxHR: 172, elevationGain: 400, calories: 600 },
  { activityId: 10, type: "trail_running", startTimeLocal: "2026-11-22 09:00:00", distance: 8300, duration: 3500, averageSpeed: 2.37, averageHR: 150, maxHR: 170, elevationGain: 150, calories: 610 },
  { activityId: 11, type: "lap_swimming", startTimeLocal: "2026-10-12 07:00:00", distance: 1500, duration: 2000, averageSpeed: 0.75, averageHR: 135, maxHR: 150, elevationGain: null, calories: 300 },
  { activityId: 12, type: "lap_swimming", startTimeLocal: "2026-11-12 07:00:00", distance: 1500, duration: 1900, averageSpeed: 0.79, averageHR: 132, maxHR: 147, elevationGain: null, calories: 290 },
  { activityId: 13, type: "otro_deporte", startTimeLocal: "2026-10-25 12:00:00", distance: 6000, duration: 2000, averageSpeed: 3.0, averageHR: 140, maxHR: 160, elevationGain: 0, calories: 350 },
  { activityId: 14, type: "otro_deporte", startTimeLocal: "2026-11-25 12:00:00", distance: 0, duration: 1800, averageSpeed: null, averageHR: 125, maxHR: 145, elevationGain: null, calories: 200 },
  { activityId: 15, type: "running", startTimeLocal: "2026-11-30 08:00:00", distance: 3000, duration: 1500, averageSpeed: 2.0, averageHR: 0, maxHR: 0, elevationGain: 0, calories: 0 },
  { activityId: 16, type: "running", startTimeLocal: "2026-11-28 08:00:00", distance: 6250, duration: 2100, averageSpeed: 6250 / 2100, averageHR: 152, maxHR: 171, elevationGain: 30, calories: 480 },
];

const pares = [];
const resultados = [];
for (let i = 0; i < ACT.length; i++) for (let j = 0; j < ACT.length; j++) {
  if (i === j) continue;
  const a = ACT[i], b = ACT[j];
  const c = L.compararActividades(a, b);
  const caso = { i: a.activityId, j: b.activityId, comparacion: limpio(c) };
  if (c.comparable) {
    caso.resumen = L.resumenComparacion(c);
    caso.texto = L.textoParaClaude(c);
  } else {
    caso.resumen = L.resumenComparacion(c);
    caso.texto = L.textoParaClaude(c);
  }
  resultados.push(caso);
}

// Selección: marcar y desmarcar (máximo dos, mismo deporte)
const seleccion = [];
let sel = [];
for (const id of [1, 2, 1, 5, 3, 2, 7]) {
  const r = ACT.find(x => x.activityId === id);
  const m = L.marcarComparar(sel, r);
  seleccion.push({ id, sel: m.sel.map(x => x.activityId), aviso: m.aviso });
  sel = m.sel;
}
const avisos = [];
const subconjuntos = [[], [ACT[0]], [ACT[0], ACT[1]], [ACT[0], ACT[4]], [ACT[4], ACT[5]], [ACT[10], ACT[11]], [ACT[12]], [ACT[12], ACT[13]]];
const selecciones = [[], [ACT[0]], [ACT[4]], [ACT[12]]];
for (const L_ of subconjuntos) for (const s of selecciones) {
  avisos.push({ L: L_.map(x => x.activityId), sel: s.map(x => x.activityId), aviso: L.avisoComparar(L_, s) });
}
const fmt = [];
for (const k of ["dist", "tiempo", "ritmo", "ritmo100", "velocidad", "fc", "fcmax", "desnivel", "kcal"]) {
  for (const v of [null, 0, 5, 36, 360, 1800, 3725]) fmt.push({ k, v, valor: L.fmtValorCmp(k, v), dif: L.fmtDifCmp(k, v), pct: L.fmtPctCmp(v === null ? null : v / 100) });
}
fs.writeFileSync(path.join(__dirname, "casos_comparar.json"), JSON.stringify({ ACT, resultados, seleccion, avisos, fmt }, null, 1) + "\n", "utf8");
console.log("parejas", resultados.length, "selecciones", seleccion.length, "avisos", avisos.length, "formatos", fmt.length);
