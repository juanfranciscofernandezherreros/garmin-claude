// Captura de referencia de dayPlan() y nutDay() de ui/plan.js (spec 0089, T015e, paso 2).
// Parte de la referencia sintética (referencia.json) y cambia solo lo que cada variante prueba.
// Guarda, por variante, el plan de entrada y la salida de Node.
//   node backend/tests/golden/capturar_dia.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const FICHEROS = ["formato.js", "tipos.js", "plan.js", "salud.js", "resumen.js", "forma.js", "actividad.js", "agenda.js", "nutricion.js"];
const codigo = FICHEROS.map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, "referencia.json"), "utf8"));
const copia = o => JSON.parse(JSON.stringify(o));

function variantes() {
  const base = ref.PL;
  const v = {};
  v.base = copia(base);
  v.calidad = copia(base);
  v.calidad.weeks.forEach((w, i) => { w.calidad = i % 2 ? 4 : 6.5; });
  v.cuarto = copia(base);
  v.cuarto.weeks.forEach((w, i) => { w.n = 6 + i * 3; });
  v.sin_carrera = copia(base);
  v.sin_carrera.races = [];
  v.domingo = copia(base);
  v.domingo.races = [{ fecha: "2099-03-08", nombre: "Carrera dominical sintética", distancia: "10", provisional: 0 }];
  v.dias = copia(base);
  v.dias.dias = {
    "2099-03-03": { t: "q", label: "Series sintéticas", km: 6.1, w: 0 },
    "2099-03-04": { t: "l", label: "Tirada sintética", km: 14, w: 0 },
    "2099-03-05": { t: "rest", label: "Descanso", km: 0, w: 0 },
  };
  v.personalizado = copia(base);
  v.personalizado.textos.nutricion_diaria = { "2099-03-04": { kcal: 2600, hc: 330, proteina: 140, grasa: 65 } };
  v.sin_deficit = copia(base);
  v.sin_deficit.textos.sin_deficit = [{ desde: "2099-03-02", hasta: "2099-03-05", motivo: "Viaje sintético" }];
  v.sin_motivo = copia(base);
  v.sin_motivo.textos.sin_deficit = [];
  return v;
}

const salida = {};
for (const [nombre, PL] of Object.entries(variantes())) {
  const D = copia(ref.D || []);
  const L = vm.runInNewContext(codigo + "\n;({dayPlan, nutDay})", { PL, D }, { filename: FICHEROS.join("+") });
  const M = copia(L.dayPlan());
  const nut = {};
  for (const k of Object.keys(M)) nut[k] = copia(L.nutDay(k, L.dayPlan()[k]) ?? null);
  salida[nombre] = { plan: PL, dias: M, nut };
}
fs.writeFileSync(path.join(__dirname, "casos_dia.json"), JSON.stringify(salida, null, 1) + "\n", "utf8");
console.log("variantes de plan diario escritas:", Object.keys(salida).length);
