// Captura de referencia de basculaDatos() y proximaRevision() de ui/peso.js (spec 0089, T015, paso 6).
//   node backend/tests/golden/capturar_bascula.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const codigo = ["formato.js", "peso.js"].map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");

const BASCULAS = {
  vacia: [],
  una: [{ fecha: "2026-12-01", peso: 78.4, grasa: 20.1 }],
  varias: [
    { fecha: "2026-11-03", peso: 79.0, grasa: 21.0, musculo: 35.2, agua: 55.0 },
    { fecha: "2026-11-10", peso: 78.4, grasa: 20.5, agua: 55.0 },
    { fecha: "2026-11-17", peso: 78.4, grasa: null, puntuacion: 70, basal: 1700 },
    { fecha: "2026-12-01", peso: 77.9, grasa: 20.2, musculo: 35.2, puntuacion: 68, osea: 3.1, visceral: 6, edad: 30 },
  ],
  sinAnterior: [
    { fecha: "2026-11-03", peso: 79.0 },
    { fecha: "2026-11-10", peso: 79.0, osea: 3.1, basal: 1650 },
  ],
};
const HOYS = ["2026-12-08", "2026-12-06", "2026-11-20"];

const salida = [];
for (const [nombre, bascula] of Object.entries(BASCULAS)) {
  for (const hoy of HOYS) {
    const PL = { bascula: JSON.parse(JSON.stringify(bascula)) };
    const L = vm.runInNewContext(codigo + "\n;({basculaDatos})", { PL }, { filename: "peso" });
    salida.push({ variante: nombre, hoy, salida: JSON.parse(JSON.stringify(L.basculaDatos(hoy))) });
  }
}
fs.writeFileSync(path.join(__dirname, "casos_bascula.json"), JSON.stringify(salida, null, 1) + "\n", "utf8");
console.log("casos de báscula escritos:", salida.length);
