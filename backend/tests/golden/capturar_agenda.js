// Captura de referencia de la Agenda de ui/agenda.js (spec 0089, T015, paso 9). Plan y salud sintéticos en 2026.
//   node backend/tests/golden/capturar_agenda.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const FICHEROS = ["formato.js", "tipos.js", "plan.js", "salud.js", "resumen.js", "forma.js", "actividad.js", "agenda.js", "nutricion.js"];
const codigo = FICHEROS.map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, "referencia.json"), "utf8"));
// undefined → null: el JSON de la captura y el de Python tienen las mismas claves
const limpio = o => JSON.parse(JSON.stringify(o, (k, v) => (v === undefined ? null : v)));

const DIAS = {
  "2026-11-28": { t: "rest", label: "Descanso", km: 0, w: 0 },
  "2026-11-29": { t: "e", label: "Rodaje fácil + rectas", km: 8, w: 0, st: [["Ritmo", "suave, por debajo de 130 ppm"]] },
  "2026-11-30": { t: "q", label: "Series de 1000 m", km: 10, w: 0 },
  "2026-12-01": { t: "gym", label: "Funcional de fuerza", km: 0, v: "A", w: 0 },
  "2026-12-02": { t: "l", label: "Tirada larga", km: 14, w: 0 },
  "2026-12-03": { t: "hx", label: "Funcional suave", km: 0, w: 0 },
  "2026-12-04": { t: "r", label: "Carrera sintética 10K", km: 10, w: 0 },
  "2026-12-05": { t: "px", label: "Pilates", km: 0, w: 0 },
  "2026-12-06": { t: "x", label: "Libre: senderismo, bici o descanso", km: 0, w: 0 },
  "2026-12-07": { t: "e", label: "Rodaje suave", km: 5, w: 0 },
  "2026-12-08": { t: "q", label: "Tempo sintético", km: 8, w: 0 },
};
const actividadesExtra = [
  { activityName: "Serie rápida", type: "running", startTimeLocal: "2026-11-30T08:00:00", distance: 9600, duration: 3000, calories: 700, averageHR: 175, maxHR: 185, averageSpeed: 3.2, aerobicTrainingEffect: 4.1, activityTrainingLoad: 180, locationName: "Pista" },
  { activityName: "Rodaje lento", type: "running", startTimeLocal: "2026-12-07T07:30:00", distance: 5200, duration: 1800, calories: 350, averageHR: 128, maxHR: 140, averageSpeed: 2.9, aerobicTrainingEffect: 2.1, activityTrainingLoad: 50, locationName: null },
  { activityName: "Spinning mañana", type: "indoor_cycling", startTimeLocal: "2026-12-07T19:00:00", distance: 0, duration: 2700, calories: 450, averageHR: 140, maxHR: 160, aerobicTrainingEffect: 3.6, activityTrainingLoad: 90, locationName: "Gimnasio" },
  { activityName: "Fuerza", type: "strength_training", startTimeLocal: "2026-12-01T19:00:00", distance: 0, duration: 2400, calories: 300, averageHR: 110, maxHR: 130, aerobicTrainingEffect: 1.2, activityTrainingLoad: 35, locationName: null },
  { activityName: "Tirada", type: "running", startTimeLocal: "2026-12-02T09:00:00", distance: 15100, duration: 5400, calories: 1100, averageHR: 150, maxHR: 168, averageSpeed: 2.8, aerobicTrainingEffect: 3.2, activityTrainingLoad: 150, locationName: "Casa de Campo" },
  { activityName: "Carrera sintética", type: "running", startTimeLocal: "2026-12-04T10:00:00", distance: 10050, duration: 3000, calories: 800, averageHR: 166, maxHR: 180, averageSpeed: 3.35, aerobicTrainingEffect: 4.5, activityTrainingLoad: 210, locationName: "Retiro" },
];
const HEALTH = [
  { fecha: "2026-12-01", sueno_h: 6.1, sueno_pts: 55, profundo_h: 0.9, rem_h: 1.2, vfc: 44, vfc_7d: 50, vfc_estado: "LOW", vfc_baja: 48, vfc_alta: 60, fc_reposo: 52, bb_despertar: 38, bb_max: 70, bb_min: 15, estres: 30 },
  { fecha: "2026-12-06", sueno_h: 6.8, sueno_pts: 65, profundo_h: 1.1, rem_h: 1.4, vfc: 52, vfc_7d: 53, vfc_estado: "BALANCED", vfc_baja: 48, vfc_alta: 60, fc_reposo: 50, bb_despertar: 80, bb_max: 88, bb_min: 30, estres: 22 },
  { fecha: "2026-12-07", sueno_h: 7.8, sueno_pts: 82, profundo_h: 1.7, rem_h: 1.9, vfc: 58, vfc_7d: 55, vfc_estado: "BALANCED", vfc_baja: 50, vfc_alta: 62, fc_reposo: 48, bb_despertar: 80, bb_max: 92, bb_min: 25, estres: 20 },
  { fecha: "2026-12-08", sueno_h: null, sueno_pts: null, profundo_h: null, rem_h: null, vfc: null, vfc_7d: null, vfc_estado: null, vfc_baja: null, vfc_alta: null, fc_reposo: null, bb_despertar: 72, bb_max: 85, bb_min: 20, estres: null },
];
const STATS = [
  { fecha: "2026-12-06", pasos: 12500, objetivo: 10000, kcal: 2650, kcal_activas: 480 },
  { fecha: "2026-12-07", pasos: 8100, objetivo: 10000, kcal: 2400, kcal_activas: 420 },
];

const PL = limpio(ref.PL);
PL.dias = DIAS;
PL.health = HEALTH;
PL.stats = STATS;
const D = limpio(ref.D.concat(actividadesExtra));

const ctx = vm.createContext({ PL, D });
vm.runInContext(codigo + "\n;globalThis.G={dayPlan,agendaDatos,agendaSemana,diaLargo,diaCorto,lineaActividad,saludDia,agVerdict};", ctx);
const G = ctx.G;
const dias = [];
for (let i = 0; i < 12; i++) { const d = new Date("2026-11-28T00:00"); d.setDate(d.getDate() + i); dias.push(d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0")); }

const salida = { agendaDatos: [], agendaSemana: [], diaLargo: {}, diaCorto: {}, lineaActividad: [], saludDia: {} };
for (const hoy of ["2026-12-08", "2026-12-07", "2026-11-29"]) {
  const AG = limpio(G.agendaDatos(7, hoy));
  delete AG.M;
  salida.agendaDatos.push({ hoy, salida: AG });
}
const M = limpio(G.dayPlan());
for (const w of ["2026-11-30", "2026-12-07"]) salida.agendaSemana.push({ w, salida: limpio(G.agendaSemana(w, M)) });
for (const k of dias) { salida.diaLargo[k] = G.diaLargo(k); salida.diaCorto[k] = G.diaCorto(k); }
for (const r of D) salida.lineaActividad.push(limpio(G.lineaActividad(r)));
for (const k of dias) {
  const hh = HEALTH.find(h => h.fecha === k) || null;
  const s = STATS.find(x => x.fecha === k) || null;
  salida.saludDia[k] = limpio(vm.runInContext("(a,b)=>saludDia(a,b)", ctx)(hh, s));
}
salida.entrada = { weeks: PL.weeks, races: PL.races, dias: DIAS, health: HEALTH, stats: STATS, D, fechas: dias };
fs.writeFileSync(path.join(__dirname, "casos_agenda.json"), JSON.stringify(salida, null, 1) + "\n", "utf8");
console.log("agenda: hoy", salida.agendaDatos.length, "dias", dias.length);
