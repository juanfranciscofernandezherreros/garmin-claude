// Captura de referencia de ui/actividad.js (spec 0089, T015, paso 8). El reloj se fija a 2026-12-08 12:00.
//   node backend/tests/golden/capturar_actividad.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const codigo = ["formato.js", "actividad.js"].map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const copia = o => JSON.parse(JSON.stringify(o));

const D = [
  { activityName: "Rodaje Parque", type: "running", startTimeLocal: "2026-12-08T08:10:00", distance: 10200, duration: 3300, calories: 720.4, averageHR: 142.2, maxHR: 165, elevationGain: 45, averageSpeed: 3.09, aerobicTrainingEffect: 2.8, vO2MaxValue: 52, activityTrainingLoad: 95.4, locationName: "Parque Juan Carlos", avgStrideLength: 105.2, avgGroundContactTime: 240.1, avgVerticalOscillation: 8.9, avgVerticalRatio: 7.4 },
  { activityName: "Tempo", type: "running", startTimeLocal: "2026-12-06T18:30:00", distance: 8000, duration: 2500, calories: 610, averageHR: 160, maxHR: 176, elevationGain: 0, averageSpeed: 3.2, aerobicTrainingEffect: 3.7, vO2MaxValue: null, activityTrainingLoad: 120, locationName: null },
  { activityName: "Fuerza A", type: "strength_training", startTimeLocal: "2026-12-05T19:00:00", distance: 0, duration: 2700, calories: 300, averageHR: null, maxHR: 130, elevationGain: null, averageSpeed: null, aerobicTrainingEffect: 1.1, activityTrainingLoad: 30, locationName: "Gimnasio" },
  { activityName: null, type: "cycling", startTimeLocal: "2026-11-28T10:00:00", distance: 25000, duration: 3600, calories: 500, averageHR: 128, maxHR: 150, elevationGain: 220, averageSpeed: 6.9, aerobicTrainingEffect: 0, activityTrainingLoad: 0, locationName: "" },
  { activityName: "Carrera vieja", type: "running", startTimeLocal: "2026-10-20T09:00:00", distance: 21100, duration: 6600, calories: 1400, averageHR: 150, maxHR: 170, elevationGain: 120, averageSpeed: 3.2, aerobicTrainingEffect: 4.2, vO2MaxValue: 51, activityTrainingLoad: 200, locationName: "Casa de Campo" },
  { activityName: "Pilates", type: "pilates", startTimeLocal: "2026-12-08T20:00:00", distance: 0, duration: 1800, calories: 0, averageHR: 0, maxHR: 0, elevationGain: 0, averageSpeed: 0, aerobicTrainingEffect: 0, activityTrainingLoad: 0, locationName: "Casa" },
];
const NOMBRE_TIPO = t => ({ running: "Carrera", strength_training: "Fuerza", cycling: "Bici" })[t] || t;

const ctx = vm.createContext({ D: copia(D) });
vm.runInContext("Date.now = () => new Date('2026-12-08T12:00:00').getTime();", ctx);
vm.runInContext(codigo + "\n;globalThis.F={filtrarActividades,tiposPeriodo,totalesActividades,volumenSemanalAct,porTipoAct,calendarioAct,opacidadCal,ordenarActividades,buscarActividades,kpisActividad,ritmoDetalle,cortePeriodo};", ctx);
const F = ctx.F;
const iso = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");

const salida = { filtrar: [], tipos: [], totales: [], volumen: [], porTipo: [], calendario: [], opacidad: [], orden: [], buscar: [], kpis: [], ritmo: [], corte: [] };
for (const dias of [0, 7, 28]) {
  salida.corte.push({ dias, salida: F.cortePeriodo(dias) });
  for (const tipo of ["all", "running", "strength_training"]) salida.filtrar.push({ dias, tipo, salida: copia(F.filtrarActividades(dias, tipo)) });
  salida.tipos.push({ dias, salida: copia(F.tiposPeriodo(dias)) });
}
salida.totales.push({ nombre: "todas", salida: copia(F.totalesActividades(D)) });
salida.totales.push({ nombre: "sinCarreras", salida: copia(F.totalesActividades(D.filter(r => r.type !== "running"))) });
salida.totales.push({ nombre: "vacio", salida: copia(F.totalesActividades([])) });
for (const met of ["km", "h", "n"]) salida.volumen.push({ met, salida: copia(F.volumenSemanalAct(D, met)) });
salida.porTipo.push({ nombre: "todas", salida: copia(F.porTipoAct(D)) });
salida.porTipo.push({ nombre: "vacio", salida: copia(F.porTipoAct([])) });
for (const dias of [0, 28]) {
  const c = F.calendarioAct(D, dias);
  salida.calendario.push({ dias, salida: { desde: iso(c.desde), minutos: c.minutos } });
}
for (const m of [0, 10, 45, 90, 200]) salida.opacidad.push({ m, salida: F.opacidadCal(m) });
for (const orden of ["date", "dist", "dur", "cal"]) salida.orden.push({ orden, salida: copia(F.ordenarActividades(D, orden)) });
for (const q of ["", "tempo", "PARQUE", "carrera", "xyz"]) salida.buscar.push({ q, salida: copia(F.buscarActividades(D, q, NOMBRE_TIPO)) });
for (const r of D) salida.kpis.push({ nombre: r.activityName, salida: copia(F.kpisActividad(r)) });
salida.ritmo.push({ salida: copia(F.ritmoDetalle([0.5, 2.1, 0.8, 3.0, null])) });

fs.writeFileSync(path.join(__dirname, "casos_actividad.json"), JSON.stringify({ D, nombresTipo: { running: "Carrera", strength_training: "Fuerza", cycling: "Bici" }, ...salida }, null, 1) + "\n", "utf8");
console.log("casos de actividad escritos");
