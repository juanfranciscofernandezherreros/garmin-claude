// Exporta los datos de la app nativa (spec 0033): ejecuta ui/plan.js, la misma lógica que el dashboard,
// y escribe android/app/src/main/assets/datos.json. Lo llama build_dashboard.py en cada generación.
// Uso: node ui/exportar_app.js <entrada.json> <salida.json>
//   entrada: {"PL": …, "D": [actividades], "generado": "AAAA-MM-DDTHH:MM", "hoy": "AAAA-MM-DD"}
// No imprime datos: solo el número de días y de actividades.
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const VERSION = 15; // súbelo si cambia el formato; la app comprueba que coincide (Datos.kt → VERSION_DATOS)
const [entrada, salida] = process.argv.slice(2);
if (!entrada || !salida) { console.error("Uso: node ui/exportar_app.js <entrada.json> <salida.json>"); process.exit(2); }

const E = JSON.parse(fs.readFileSync(entrada, "utf8"));
// Misma lógica que el dashboard (specs 0033 y 0034): los ficheros comunes de ui/, en el mismo orden en que se usan.
// formato.js va primero: define RUN, iso, wkOf, fN, fT… igual que en el dashboard, sin copias.
const FICHEROS = ["formato.js", "tipos.js", "plan.js", "salud.js", "resumen.js", "forma.js", "actividad.js", "agenda.js", "nutricion.js"];
const planJs = FICHEROS.map(f => fs.readFileSync(path.join(__dirname, f), "utf8")).join("\n;\n");
// Esperan PL y D (actividades) globales, como en el dashboard
const L = vm.runInNewContext(
  planJs + "\n;({PALETA,sesionHecha,textoHecha,T,ti,iso,RUN,wkOf,fD,fN,dayPlan,steps,nutDay,COL,ICO,recuperacionDatos,pasosDatos,sincronizacionDatos,volBarras,umbralDatos,zapatillasDatos,estadoDatos,equilibrioDatos,vo2Datos,predDatos,carrerasSeries,marcasDatos,nivelSueno," +
  "filtrarActividades,tiposPeriodo,totalesActividades,volumenSemanalAct,porTipoAct,calendarioAct,opacidadCal,ordenarActividades,kpisActividad,ritmoDetalle," +
  "macro,subtituloFase,wkTag,PH,kmAKm,FASES_PLAN,OBJETIVO_PLAN,SEMANA_TIPO,MESES_PLAN,semanaActualPlan,cumplimientoDatos,carrerasPorDia,esClub,agendaDatos,agendaSemana,diaLargo,diaCorto,lineaActividad,saludDia,nutricionVista,comidaDeHoy,calendarioNutricion})",
  { PL: E.PL, D: E.D }, { filename: FICHEROS.join("+") });

const PL = E.PL;
const semana = n => PL.weeks.find(w => w.n === n);
const M = L.dayPlan();
const agenda = Object.keys(M).sort().map(fecha => {
  const p = M[fecha], wk = semana(p.w), nd = L.nutDay(fecha, p);
  return {
    fecha, tipo: p.t, titulo: p.label, km: typeof p.km === "number" ? p.km : 0, semana: p.w,
    fase: wk ? wk.fase : "", color: L.COL[p.t] || L.PALETA.gris, icono: L.ICO[p.t] || "",
    club: L.esClub(p),
    pendiente: !!p.locked,
    hecho: L.sesionHecha(p, E.D.filter(r => r.startTimeLocal.slice(0, 10) === fecha)),
    // Subtítulo de la ficha (openSession()): macrociclo y etiqueta de la semana; y si lleva la tabla km a km
    macro: L.subtituloFase(fecha, wk), etiqueta: wk ? L.wkTag(wk) : "", kmAKm: L.kmAKm(p),
    pasos: (wk ? L.steps(p, wk, fecha, M) : []).map(([a, b]) => ({ titulo: String(a), texto: String(b) })),
    comida: nd ? { nombre: nd.name, color: nd.col, kcal: nd.kcal, hc: nd.hc, motivo: nd.why } : null,
  };
});

const hechas = {};
for (const r of E.D) {
  const f = r.startTimeLocal.slice(0, 10);
  (hechas[f] = hechas[f] || []).push({
    id: r.activityId, texto: L.textoHecha(r), tipo: r.type, nombre: r.activityName || "", km: r.distance ? Math.round(r.distance / 10) / 100 : 0,
    duracion_s: Math.round(r.duration || 0), fc: r.averageHR || null, hora: r.startTimeLocal.slice(11, 16),
  });
}

// Forma (spec 0034): todo sale de ui/forma.js, la misma lógica que pinta el dashboard
const act = r => r ? { id: r.activityId, fecha: r.startTimeLocal, nombre: r.activityName || "", km: (r.distance || 0) / 1000 } : null;
const MK = L.marcasDatos();
const forma = {
  zapatillas: L.zapatillasDatos(),
  estado: L.estadoDatos(),
  equilibrio: L.equilibrioDatos(),
  umbral: L.umbralDatos(),
  vo2: L.vo2Datos(),
  pred: L.predDatos(),
  series: L.carrerasSeries(),
  marcas: MK.marcas.map(([nombre, metros, top]) => ({ nombre, metros, top: top.map(e => ({ t: e.t, aprox: e.ap, ...act(e.r) })) })),
  records: {
    larga: MK.longest && { ...act(MK.longest), valor: MK.longest.distance / 1000 },
    ritmo: MK.best && { ...act(MK.best), valor: MK.best.averageSpeed },
    desnivel: MK.me && { ...act(MK.me), valor: MK.me.elevationGain },
    calorias: MK.mc && { ...act(MK.mc), valor: MK.mc.calories },
    vo2: MK.mv && MK.mv.vO2MaxValue ? { ...act(MK.mv), valor: MK.mv.vO2MaxValue } : null,
  },
  salud30: (PL.health || []).slice(-30).map(r => ({ fecha: r.fecha, sueno_h: r.sueno_h ?? null, sueno_pts: r.sueno_pts ?? null, nivel: L.nivelSueno(r.sueno_pts), vfc: r.vfc ?? null, fc_reposo: r.fc_reposo ?? null })),
  pasos30: (PL.stats || []).slice(-30).map(r => ({ fecha: r.fecha, pasos: r.pasos, objetivo: r.objetivo, kcal: r.kcal, kcal_activas: r.kcal_activas })),
};
// Actividad (spec 0034): cada periodo (30, 90 días, todo) y tipo, calculado con ui/actividad.js como en el dashboard
const X = E.X || {};
const ids = L2 => L2.map(r => r.activityId);
const combo = (dias, tipo) => {
  const R0 = L.filtrarActividades(dias, tipo), C2 = L.calendarioAct(R0, dias);
  return {
    totales: L.totalesActividades(R0),
    orden: Object.fromEntries(["date", "dist", "dur", "cal"].map(o => [o, ids(L.ordenarActividades(R0, o))])),
    semanas: Object.fromEntries(["km", "h", "n"].map(m => [m, L.volumenSemanalAct(R0, m).map(([lunes, valor]) => ({ lunes, valor }))])),
    porTipo: L.porTipoAct(R0),
    calendario: { desde: L.iso(C2.desde), hasta: L.iso(new Date()), dias: Object.entries(C2.minutos).map(([fecha, min]) => ({ fecha, min, opacidad: L.opacidadCal(min) })) },
  };
};
const actividad = {
  tipos: Object.fromEntries(Object.entries(L.T).map(([k, [nombre, icono, color]]) => [k, { nombre, icono, color }])),
  periodos: [30, 90, 0].map(dias => {
    const TP = L.tiposPeriodo(dias);
    return { dias, total: TP.total, tipos: TP.tipos.map(([tipo, n]) => ({ tipo, n })),
      combos: Object.fromEntries([["all"], ...TP.tipos].map(([t]) => [t, combo(dias, t)])) };
  }),
  lista: E.D.map(r => ({ id: r.activityId, tipo: r.type, nombre: r.activityName || "", inicio: r.startTimeLocal, lugar: r.locationName || "",
    distancia: r.distance || 0, duracion: r.duration || 0, kcal: r.calories || 0, velocidad: r.averageSpeed || 0, fc: r.averageHR || null, carrera: L.RUN(r.type) })),
  detalle: Object.fromEntries(E.D.map(r => {
    const d = X[r.activityId] || {};
    const s = d.s && d.s.t ? { ...d.s, sp: d.s.sp ? L.ritmoDetalle(d.s.sp) : undefined } : null;
    return [r.activityId, { kpis: L.kpisActividad(r).map(([clave, v]) => Array.isArray(v) ? { clave, v: v[0], v2: v[1] } : { clave, v }), wx: d.wx || null, zonas: d.zones || [], s, vueltas: d.laps || [], series: d.sets || [] }];
  })),
};
// Agenda (spec 0034): todos los días desde hoy hacia atrás con su valoración y sus textos, calculados con ui/agenda.js
const G = L.agendaDatos(100000, E.hoy);
const agendaDias = {
  hoy: G.today,
  dias: G.dias.map(({ k, p, a, h, s, R }) => ({
    fecha: k, semana: L.wkOf(k), dl: L.diaLargo(k), esHoy: k === G.today,
    plan: p ? { icono: L.ICO[p.t] || "😴", label: p.label, km: p.km || 0 } : null,
    v: R.v, c: R.c, txt: R.txt,
    acts: a.map(r => ({ id: r.activityId, texto: L.lineaActividad(r) })),
    salud: (h || s) && k <= G.today ? L.saludDia(h, s) : [],
  })),
  semanas: Object.fromEntries([...new Set(G.dias.map(d => L.wkOf(d.k)))].map(w => {
    const [ak, pk] = L.agendaSemana(w, G.M), e = new Date(w + "T00:00"); e.setDate(e.getDate() + 6);
    return [w, { titulo: `Semana del ${L.fD(w + " 00:00")} al ${L.fD(L.iso(e) + " 00:00")}`, km: `🏃 ${L.fN(ak, 1)}${pk ? " de " + Math.round(pk) : ""} km` }];
  })),
  futuros: G.fut.map(k => { const p = G.M[k]; return { fecha: k, dl: L.diaCorto(k), icono: L.ICO[p.t] || "😴", label: p.label, km: p.km || 0 }; }),
};
// Plan (spec 0034): objetivo, fases, semana actual, carreras, cumplimiento y calendario, con ui/plan.js
const hoyPlan = E.hoy;
const dd = s => Math.ceil((new Date(s + "T00:00") - new Date(hoyPlan + "T00:00")) / 864e5);
const kmDia = Object.fromEntries(Object.entries(L.carrerasPorDia()).map(([k, a]) => [k, a.reduce((x, r) => x + r.distance / 1000, 0)]));
const half = PL.races.find(r => r.nombre.startsWith("Media"));
const planPestana = {
  objetivo: L.OBJETIVO_PLAN, semanaTipo: L.SEMANA_TIPO, mesDesde: L.MESES_PLAN[0], mesHasta: L.MESES_PLAN[1],
  fases: L.FASES_PLAN.map(([fechas, nombre, texto]) => ({ fechas, nombre, texto })),
  coloresFase: L.PH,
  semanaActual: L.semanaActualPlan(hoyPlan),
  media: half ? { fecha: half.fecha, dias: Math.max(0, dd(half.fecha)) } : null,
  proximas: PL.races.filter(r => dd(r.fecha) >= 0).map(r => ({ nombre: r.nombre, distancia: r.distancia, provisional: !!r.provisional, fecha: r.fecha, dias: dd(r.fecha) })),
  cumplimiento: L.cumplimientoDatos(hoyPlan),
  ritmos: PL.textos.ritmos.map(([nombre, ritmo]) => ({ nombre, ritmo })), ritmosNota: PL.textos.ritmos_nota,
  claves: PL.textos.claves.map(([titulo, texto]) => ({ titulo, texto })),
  kmDia, zaraKm: (PL.textos.zara_km || []).map(([ritmo, acumulado, tramo]) => ({ ritmo, acumulado, tramo })),
};
const C = PL.coach;
const punto = ([icono, titulo, texto]) => ({ icono, titulo, texto });
const datos = {
  version: VERSION, generado: E.generado, hoy: E.hoy,
  agenda, hechas,
  salud: { recuperacion: L.recuperacionDatos(E.hoy), pasos: L.pasosDatos(E.hoy), sincronizacion: L.sincronizacionDatos(E.hoy) },
  forma,
  actividad,
  agendaDias,
  nutricion: L.nutricionVista(E.hoy),
  comidaHoy: L.comidaDeHoy(E.hoy, M),
  // todos los días de una vez: sin «hoy», porque la app se puede abrir otro día (spec 0054)
  calendarioComidas: L.calendarioNutricion(E.hoy, M, null),
  planPestana,
  semanas: PL.weeks.map(w => ({ n: w.n, lunes: w.lunes, fase: w.fase, km: w.km, larga: w.larga, clave: w.clave, cuestas: w.cuestas, carrera: w.carrera })),
  carreras: PL.races.map(r => ({ fecha: r.fecha, nombre: r.nombre, distancia: r.distancia, provisional: !!r.provisional })),
  // Resumen completo (spec 0034): lo calcula coach.py; volBarras() es la misma que usa el dashboard
  resumen: C ? {
    fecha: C.date, titulo: C.verdict[1], color: C.verdict[0], frases: C.msg_partes || [C.msg],
    kpi: (C.kpi || []).map(([v, t]) => ({ valor: v, texto: t })),
    prioridades: (C.actions || []).map(punto), bien: (C.good || []).map(punto), vigilar: (C.watch || []).map(punto), notas: (C.info || []).map(punto),
    volumen: L.volBarras(C.vol || []),
  } : null,
};
fs.mkdirSync(path.dirname(salida), { recursive: true });
fs.writeFileSync(salida, JSON.stringify(datos), "utf8");
console.log(`datos.json de la app nativa: ${agenda.length} días del plan, ${E.D.length} actividades`);
