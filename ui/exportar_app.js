// Exporta los datos de la app nativa (spec 0033): ejecuta ui/plan.js, la misma lógica que el dashboard,
// y escribe android/app/src/main/assets/datos.json. Lo llama build_dashboard.py en cada generación.
// Uso: node ui/exportar_app.js <entrada.json> <salida.json>
//   entrada: {"PL": …, "D": [actividades], "generado": "AAAA-MM-DDTHH:MM", "hoy": "AAAA-MM-DD"}
// No imprime datos: solo el número de días y de actividades.
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const VERSION = 1; // súbelo si cambia el formato; la app comprueba que coincide (Datos.kt → VERSION_DATOS)
const [entrada, salida] = process.argv.slice(2);
if (!entrada || !salida) { console.error("Uso: node ui/exportar_app.js <entrada.json> <salida.json>"); process.exit(2); }

const E = JSON.parse(fs.readFileSync(entrada, "utf8"));
const planJs = fs.readFileSync(path.join(__dirname, "plan.js"), "utf8");
// plan.js espera PL e iso() globales, como en el dashboard
const L = vm.runInNewContext(
  "const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());\n" +
  planJs + "\n;({dayPlan,steps,nutDay,COL,ICO})",
  { PL: E.PL }, { filename: "plan.js" });

const PL = E.PL;
const semana = n => PL.weeks.find(w => w.n === n);
const M = L.dayPlan();
const agenda = Object.keys(M).sort().map(fecha => {
  const p = M[fecha], wk = semana(p.w), nd = L.nutDay(fecha, p);
  return {
    fecha, tipo: p.t, titulo: p.label, km: typeof p.km === "number" ? p.km : 0, semana: p.w,
    fase: wk ? wk.fase : "", color: L.COL[p.t] || "#94a3b8", icono: L.ICO[p.t] || "",
    pendiente: !!p.locked,
    pasos: (wk ? L.steps(p, wk) : []).map(([a, b]) => ({ titulo: String(a), texto: String(b) })),
    comida: nd ? { nombre: nd.name, color: nd.col, kcal: nd.kcal, hc: nd.hc, motivo: nd.why } : null,
  };
});

const hechas = {};
for (const r of E.D) {
  const f = r.startTimeLocal.slice(0, 10);
  (hechas[f] = hechas[f] || []).push({
    tipo: r.type, nombre: r.activityName || "", km: r.distance ? Math.round(r.distance / 10) / 100 : 0,
    duracion_s: Math.round(r.duration || 0), fc: r.averageHR || null, hora: r.startTimeLocal.slice(11, 16),
  });
}

const C = PL.coach;
const datos = {
  version: VERSION, generado: E.generado, hoy: E.hoy,
  agenda, hechas,
  semanas: PL.weeks.map(w => ({ n: w.n, lunes: w.lunes, fase: w.fase, km: w.km, larga: w.larga, clave: w.clave, cuestas: w.cuestas, carrera: w.carrera })),
  carreras: PL.races.map(r => ({ fecha: r.fecha, nombre: r.nombre, distancia: r.distancia, provisional: !!r.provisional })),
  resumen: C ? { titulo: C.verdict[1], color: C.verdict[0], frases: C.msg_partes || [], kpi: (C.kpi || []).map(([v, t]) => ({ valor: v, texto: t })) } : null,
};
fs.mkdirSync(path.dirname(salida), { recursive: true });
fs.writeFileSync(salida, JSON.stringify(datos), "utf8");
console.log(`datos.json de la app nativa: ${agenda.length} días del plan, ${E.D.length} actividades`);
