// Captura de referencia de recuperacionDatos(), sincronizacionDatos() y pasosDatos() de ui/salud.js
// (spec 0089, T015, paso 7).   node backend/tests/golden/capturar_salud.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const codigo = ["formato.js", "salud.js"].map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const copia = o => JSON.parse(JSON.stringify(o));

// Un día de salud con todos los campos (sin undefined: null cuando no hay dato)
const dia = (fecha, o = {}) => Object.assign({
  fecha, sueno_h: 7.4, sueno_pts: 82, profundo_h: 1.6, rem_h: 1.8, vfc: 58, vfc_7d: 56, vfc_estado: "BALANCED",
  vfc_baja: 50, vfc_alta: 62, fc_reposo: 49, bb_despertar: 74, bb_max: 90, bb_min: 22, estres: 25,
}, o);
const fechas = ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08"];
const SALUD = {
  vacia: [],
  buena: fechas.map(f => dia(f)),
  mala: fechas.map((f, i) => dia(f, i === 7 ? { sueno_h: 5.2, sueno_pts: 48, vfc: 40, vfc_estado: "LOW", fc_reposo: 56, bb_despertar: 35, bb_min: 10 } : {})),
  soloSueno: fechas.map((f, i) => dia(f, i === 7 ? { vfc: null, vfc_estado: null, fc_reposo: null, bb_despertar: null, bb_max: null } : {})),
  sinHoy: fechas.slice(0, 7).map(f => dia(f)),
  nulos: fechas.map((f, i) => dia(f, i === 7 ? { sueno_h: null, sueno_pts: null, vfc_baja: 0, vfc_alta: null, vfc_7d: null, fc_reposo: 0, bb_despertar: null, bb_max: 60, estres: -1 } : { fc_reposo: i % 2 ? 0 : 50 })),
};
const HOYS = ["2026-12-08", "2026-12-07", "2026-11-30"];
const SYNC = { nula: null, hoy: "2026-12-08T07:30", ayer: "2026-12-07T21:05" };
const STATS = {
  vacia: [],
  normal: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i, j) => ({ fecha: `2026-11-${String(20 + j).padStart(2, "0")}`, pasos: 6000 + i * 300, objetivo: 10000, kcal: 2300 + i * 10, kcal_activas: 400 + i })),
  objetivoCero: [{ fecha: "2026-12-07", pasos: 3000, objetivo: 0, kcal: 2200, kcal_activas: 300 }, { fecha: "2026-12-08", pasos: 4000, objetivo: 0, kcal: 2250, kcal_activas: 310 }],
};

const salida = { recuperacion: [], sincronizacion: [], pasos: [] };
for (const [nombre, health] of Object.entries(SALUD)) for (const hoy of HOYS) {
  const L = vm.runInNewContext(codigo + "\n;({recuperacionDatos})", { PL: { health: copia(health) } }, { filename: "salud" });
  salida.recuperacion.push({ variante: nombre, hoy, salida: copia(L.recuperacionDatos(hoy)) });
}
for (const [nombre, sync] of Object.entries(SYNC)) for (const hoy of HOYS) {
  const L = vm.runInNewContext(codigo + "\n;({sincronizacionDatos})", { PL: { sync, stats: STATS.normal } }, { filename: "salud" });
  salida.sincronizacion.push({ variante: nombre, hoy, sync, salida: copia(L.sincronizacionDatos(hoy)) });
}
for (const [nombre, stats] of Object.entries(STATS)) for (const hoy of HOYS) {
  const L = vm.runInNewContext(codigo + "\n;({pasosDatos})", { PL: { stats: copia(stats) } }, { filename: "salud" });
  salida.pasos.push({ variante: nombre, hoy, salida: copia(L.pasosDatos(hoy)) });
}
// Entradas para Python (los mismos datos que usa Node)
salida.entrada = { salud: SALUD, sync: SYNC, stats: STATS };
fs.writeFileSync(path.join(__dirname, "casos_salud.json"), JSON.stringify(salida, null, 1) + "\n", "utf8");
console.log("recuperacion", salida.recuperacion.length, "sincronizacion", salida.sincronizacion.length, "pasos", salida.pasos.length);
