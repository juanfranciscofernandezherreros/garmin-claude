// Captura de referencia de comidaDelDia() y calendarioNutricion() de ui/nutricion.js (spec 0089, T015e, paso 4).
//   node backend/tests/golden/capturar_calendario.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const FICHEROS = ["formato.js", "tipos.js", "plan.js", "salud.js", "resumen.js", "forma.js", "actividad.js", "agenda.js", "nutricion.js"];
const codigo = FICHEROS.map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, "referencia.json"), "utf8"));
const copia = o => JSON.parse(JSON.stringify(o));

const salida = {};
for (const hoy of ["2026-12-08", "2026-11-28", "2027-02-10"]) {
  const PL = copia(ref.PL), D = copia(ref.D || []);
  const L = vm.runInNewContext(codigo + "\n;({dayPlan, comidaDelDia, calendarioNutricion})", { PL, D }, { filename: FICHEROS.join("+") });
  const M = copia(L.dayPlan());
  const cal = copia(L.calendarioNutricion(hoy, M, hoy));
  const comidas = {};
  for (const k of Object.keys(M)) comidas[k] = copia(L.comidaDelDia(k, M, hoy) ?? null);
  salida[hoy] = { calendario: cal, comidas };
}
fs.writeFileSync(path.join(__dirname, "casos_calendario.json"), JSON.stringify(salida, null, 1) + "\n", "utf8");
console.log("fechas escritas:", Object.keys(salida).length);
