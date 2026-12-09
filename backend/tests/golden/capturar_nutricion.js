// Captura de referencia de la sección Nutrición (spec 0089, T015e). Evalúa ui/*.js en un contexto aislado (vm)
// y guarda nutricionVista() con la referencia sintética. Sin DOM ni red.
//   node backend/tests/golden/capturar_nutricion.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const RAIZ = path.resolve(__dirname, "..", "..", "..");
const UI = path.join(RAIZ, "ui");
const FICHEROS = ["formato.js", "tipos.js", "plan.js", "salud.js", "resumen.js", "forma.js", "actividad.js", "agenda.js", "nutricion.js"];
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, "referencia.json"), "utf8"));
const codigo = FICHEROS.map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const L = vm.runInNewContext(codigo + "\n;({nutricionVista, dayPlan, nutDay})", { PL: ref.PL, D: ref.D }, { filename: FICHEROS.join("+") });

const fechas = ["2026-12-08", "2026-11-28", "2027-02-10"];
const casos = {};
for (const hoy of fechas) casos[hoy] = JSON.parse(JSON.stringify(L.nutricionVista(hoy)));
fs.writeFileSync(path.join(__dirname, "casos_nutricion.json"), JSON.stringify(casos, null, 1) + "\n", "utf8");
console.log("casos de nutrición escritos:", Object.keys(casos).length, "fechas");
