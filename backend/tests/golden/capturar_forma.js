// Captura de referencia de ui/forma.js (spec 0089, T015). El reloj se fija a 2026-12-08 12:00.
//   node backend/tests/golden/capturar_forma.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const codigo = ["formato.js", "forma.js"].map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const copia = o => JSON.parse(JSON.stringify(o === undefined ? null : o));

const OBJ = { media: "5:15 /km", revision: "el 13 de marzo" };
const PESO = { profile: 72.5, series: [{ fecha: "2026-11-01", kg: 73.9 }, { fecha: "2026-12-01", kg: 73.1 }] };

// ---- Umbral de lactato ----
const LT = [
  { fecha: "2026-03-10", velocidad: 3.0, fc: 160, potencia: 250 },
  { fecha: "2026-06-02", velocidad: 3.2, fc: 165, potencia: 265 },
  { fecha: "2026-09-15", velocidad: 3.3, fc: null, potencia: 275 },
  { fecha: "2026-11-20", velocidad: 3.5, fc: 168, potencia: 290 },
];
const umbral = [
  { nombre: "completo", PL: { textos: { objetivo: OBJ }, lt: LT, weight: PESO } },
  { nombre: "una medicion", PL: { textos: { objetivo: OBJ }, lt: [{ fecha: "2026-11-20", velocidad: 3.5, fc: 168, potencia: null }], weight: PESO } },
  { nombre: "sin mediciones", PL: { textos: { objetivo: OBJ }, lt: [], weight: PESO } },
  { nombre: "sin lt", PL: { textos: { objetivo: OBJ }, weight: PESO } },
  { nombre: "peso nulo usa perfil", PL: { textos: { objetivo: OBJ }, lt: LT, weight: { profile: 70, series: [{ fecha: "2026-12-01", kg: null }] } } },
  { nombre: "peso cero usa perfil", PL: { textos: { objetivo: OBJ }, lt: LT, weight: { profile: 69.9, series: [{ fecha: "2026-12-01", kg: 0 }] } } },
  { nombre: "solo fc", PL: { textos: { objetivo: OBJ }, lt: [{ fecha: "2026-10-01", velocidad: null, fc: 150, potencia: null }, { fecha: "2026-11-01", velocidad: null, fc: 155, potencia: null }], weight: PESO } },
];

// ---- Estado y equilibrio ----
const estado = [
  { nombre: "completo", PL: { estado: { fecha: "2026-12-07", codigo: "PRODUCTIVE_3", carga_aguda: 312.4, carga_cronica: 250.9, ratio: 1.2456, ratio_estado: "OPTIMAL" } } },
  { nombre: "sin ratio", PL: { estado: { fecha: "2026-12-07", codigo: "OVERREACHING", carga_aguda: null, carga_cronica: 200, ratio: null, ratio_estado: null } } },
  { nombre: "codigos fuera de tabla", PL: { estado: { fecha: "2026-12-07", codigo: "NUEVO_CODIGO", carga_aguda: 0, carga_cronica: -2.5, ratio: 0.5, ratio_estado: "VERY_HIGH_2" } } },
  { nombre: "sin codigo", PL: { estado: { fecha: "2026-12-07", codigo: null, carga_aguda: 401.5, carga_cronica: 300.5, ratio: 2.0, ratio_estado: "RARO" } } },
  { nombre: "sin estado", PL: {} },
];
const equilibrio = [
  { nombre: "completo", PL: { equilibrio: { fecha: "2026-12-07", codigo: "AEROBIC_LOW_SHORTAGE", filas: [
    { clave: "baja", valor: 120.4, min: 150, max: 250 },
    { clave: "alta", valor: 60, min: 40, max: 90 },
    { clave: "anaerobica", valor: 10, min: 0, max: 30 },
    { clave: "otra", valor: 5, min: null, max: null },
    { clave: "vacia", valor: null, min: 10, max: 20 } ] } } },
  { nombre: "cero y dentro", PL: { equilibrio: { fecha: "2026-12-07", codigo: "BALANCED", filas: [
    { clave: "baja", valor: 200, min: 150, max: 250 },
    { clave: "alta", valor: 0, min: 0, max: 0 } ] } } },
  { nombre: "sin filas", PL: { equilibrio: { fecha: "2026-12-07", codigo: "FUERA_DE_CATALOGO_2", filas: [] } } },
  { nombre: "sin equilibrio", PL: {} },
];

// ---- Zapatillas ----
const zapatillas = [
  { nombre: "completo", PL: { material: { fecha: "2026-12-01", zapatillas: [
    { nombre: "Dynablast 6", km: 420.3, actividades: 55, limite_km: 600 },
    { nombre: "Gastada", km: 700, actividades: null, limite_km: 600 },
    { nombre: "Sin limite", km: 100, actividades: 3, limite_km: null },
    { nombre: "Ochenta", km: 480, actividades: 40, limite_km: 600 },
    { nombre: "Justo", km: 600, actividades: 70, limite_km: 600 },
    { nombre: "Limite cero", km: 12, actividades: 1, limite_km: 0 } ] } } },
  { nombre: "lista vacia", PL: { material: { fecha: "2026-12-01", zapatillas: [] } } },
  { nombre: "sin material", PL: {} },
];

// ---- VO2 y predicción ----
const vo2 = [
  { nombre: "completo", PL: { vo2: [
    { fecha: "2026-03-01", valor: 48.0 }, { fecha: "2026-06-01", valor: 49.5 },
    { fecha: "2026-09-03", valor: 50.0 }, { fecha: "2026-12-01", valor: 50.2 } ] } },
  { nombre: "limite de 90 dias y redondeo medio", PL: { vo2: [
    { fecha: "2026-03-01", valor: 48.0 }, { fecha: "2026-09-09", valor: 49.0 },
    { fecha: "2026-09-10", valor: 49.9 }, { fecha: "2026-12-01", valor: 50.25 } ] } },
  { nombre: "sin registros anteriores a 90 dias", PL: { vo2: [
    { fecha: "2026-11-01", valor: 49.0 }, { fecha: "2026-12-01", valor: 50.2 } ] } },
  { nombre: "una medicion", PL: { vo2: [{ fecha: "2026-12-01", valor: 50.2 }] } },
  { nombre: "sin vo2", PL: { vo2: [] } },
];
const pred = [
  { nombre: "completo con nulo", PL: { textos: { objetivo: OBJ }, pred: [
    { fecha: "2026-03-01", t5k: 1500, t10k: 3200, media: 6900, maraton: 14800 },
    { fecha: "2026-09-09", t5k: 1420, t10k: 3050, media: 6600, maraton: 14000 },
    { fecha: "2026-12-01", t5k: 1380, t10k: null, media: 6500, maraton: 13900 } ] } },
  { nombre: "una prediccion", PL: { textos: { objetivo: OBJ }, pred: [
    { fecha: "2026-12-01", t5k: 1380, t10k: 2850, media: 6500, maraton: 13900 } ] } },
  { nombre: "cero no cuenta como tiempo", PL: { textos: { objetivo: OBJ }, pred: [
    { fecha: "2026-09-01", t5k: 1420, t10k: 3100, media: 6600, maraton: 14000 },
    { fecha: "2026-12-01", t5k: 1380, t10k: 0, media: 6500, maraton: 13900 } ] } },
  { nombre: "sin predicciones", PL: { textos: { objetivo: OBJ }, pred: [] } },
];

// ---- Carreras, series y marcas ----
const CARR = [
  { activityName: "Media en Madrid", type: "running", startTimeLocal: "2026-11-22T09:00:00", distance: 21120, duration: 6600, averageSpeed: 3.2, averageHR: 165, elevationGain: 80, calories: 1500, vO2MaxValue: 52, fs: [285, 470, 1450, 3000] },
  { activityName: "Rodaje", type: "running", startTimeLocal: "2026-11-20T08:00:00", distance: 8000, duration: 2640, averageSpeed: 3.03, averageHR: 142, elevationGain: null, calories: 520, vO2MaxValue: null, fs: [] },
  { activityName: "Tirada 10", type: "running", startTimeLocal: "2026-11-15T08:30:00", distance: 10100, duration: 3100, averageSpeed: 3.26, averageHR: null, elevationGain: 30, calories: 700, vO2MaxValue: 51, fs: [null, null, 1480] },
  { activityName: "Cinta 5K", type: "treadmill_running", startTimeLocal: "2026-11-10T19:00:00", distance: 5000, duration: 1500, averageSpeed: 0, averageHR: 150, elevationGain: 0, calories: 350, vO2MaxValue: 50, fs: [null, null, 1490] },
  { activityName: "Ciclo", type: "cycling", startTimeLocal: "2026-11-08T10:00:00", distance: 40000, duration: 5000, averageSpeed: 8, averageHR: 128, elevationGain: 900, calories: 900, vO2MaxValue: 60, fs: [] },
  { activityName: "Carrera corta", type: "running", startTimeLocal: "2026-11-01T07:30:00", distance: 800, duration: 240, averageSpeed: 3.33, averageHR: 150, elevationGain: 5, calories: 90, vO2MaxValue: 49, fs: [200, null, null] },
  { activityName: "Parcial cero", type: "running", startTimeLocal: "2026-10-20T09:00:00", distance: 1000, duration: 320, averageSpeed: 3.1, averageHR: 0, elevationGain: 12, calories: 120, vO2MaxValue: null, fs: [0, null, null] },
  { activityName: "Media empate", type: "running", startTimeLocal: "2026-10-05T09:00:00", distance: 21120, duration: 6800, averageSpeed: 3.1, averageHR: 170, elevationGain: 80, calories: 1520, vO2MaxValue: 52, fs: [300, 490, 1500, 3100] },
  { activityName: "Maraton", type: "running", startTimeLocal: "2026-09-27T08:00:00", distance: 42300, duration: 14000, averageSpeed: 3.02, averageHR: 170, elevationGain: 210, calories: 3100, vO2MaxValue: 51, fs: [] },
];
const carreras = [
  { nombre: "completo", D: CARR },
  { nombre: "sin carreras", D: CARR.filter(r => r.type === "cycling") },
  { nombre: "vacio", D: [] },
];
const marcas = carreras.map(c => ({ nombre: c.nombre, D: c.D }));

// ---- Sueño y traducciones ----
const sueno = [null, 0, 59, 60, 79, 80, 100].map(s => ({ s, salida: null }));
const traducir = [
  { tabla: "ESTADOS_ENT", codigo: "PRODUCTIVE_3" },
  { tabla: "ESTADOS_ENT", codigo: "PEAKING" },
  { tabla: "ESTADOS_ENT", codigo: "DESCONOCIDO_12" },
  { tabla: "ESTADOS_ENT", codigo: "" },
  { tabla: "ESTADOS_ENT", codigo: null },
  { tabla: "RATIOS_CARGA", codigo: "LOW" },
  { tabla: "RATIOS_CARGA", codigo: "VERY_HIGH_2" },
  { tabla: "EQUILIBRIOS", codigo: "ABOVE_TARGETS" },
];
const ago = [
  { nombre: "90 dias", A: [{ fecha: "2026-03-01" }, { fecha: "2026-09-09" }, { fecha: "2026-09-10" }, { fecha: "2026-12-01" }], n: 90 },
  { nombre: "hoy", A: [{ fecha: "2026-03-01" }, { fecha: "2026-12-01" }], n: 0 },
  { nombre: "ninguno anterior", A: [{ fecha: "2026-11-01" }, { fecha: "2026-12-01" }], n: 90 },
  { nombre: "un año", A: [{ fecha: "2025-11-20" }, { fecha: "2026-03-01" }, { fecha: "2026-12-01" }], n: 365 },
];

const ctx = vm.createContext({ PL: {}, D: [] });
vm.runInContext("Date.now = () => new Date('2026-12-08T12:00:00').getTime();", ctx);
vm.runInContext(codigo + "\n;globalThis.F={umbralDatos,estadoDatos,equilibrioDatos,zapatillasDatos,vo2Datos,predDatos,carrerasSeries,marcasDatos,nivelSueno,ago,ltPts,"
  + "traducir:(nombre,c)=>traducirGarmin({ESTADOS_ENT,RATIOS_CARGA,EQUILIBRIOS}[nombre],c),carrerasConDistancia};", ctx);
const F = ctx.F;

function conPL(PL, fn) { ctx.PL = copia(PL); ctx.D = []; return copia(fn()); }
function conD(D, fn) { ctx.D = copia(D); return copia(fn()); }

const salida = {
  umbral: umbral.map(c => ({ nombre: c.nombre, PL: c.PL, salida: conPL(c.PL, () => F.umbralDatos()) })),
  estado: estado.map(c => ({ nombre: c.nombre, PL: c.PL, salida: conPL(c.PL, () => F.estadoDatos()) })),
  equilibrio: equilibrio.map(c => ({ nombre: c.nombre, PL: c.PL, salida: conPL(c.PL, () => F.equilibrioDatos()) })),
  zapatillas: zapatillas.map(c => ({ nombre: c.nombre, PL: c.PL, salida: conPL(c.PL, () => F.zapatillasDatos()) })),
  vo2: vo2.map(c => ({ nombre: c.nombre, PL: c.PL, salida: conPL(c.PL, () => F.vo2Datos()) })),
  pred: pred.map(c => ({ nombre: c.nombre, PL: c.PL, salida: conPL(c.PL, () => F.predDatos()) })),
  carreras: carreras.map(c => ({ nombre: c.nombre, D: c.D, series: conD(c.D, () => F.carrerasSeries()) })),
  marcas: marcas.map(c => ({ nombre: c.nombre, D: c.D, salida: conD(c.D, () => F.marcasDatos()) })),
  nivelSueno: sueno.map(c => ({ s: c.s, salida: F.nivelSueno(c.s) })),
  traducir: traducir.map(c => ({ tabla: c.tabla, codigo: c.codigo, salida: F.traducir(c.tabla, c.codigo) })),
  ago: ago.map(c => ({ nombre: c.nombre, A: c.A, n: c.n, salida: copia(F.ago(copia(c.A), c.n)) })),
  ltPts: [{ k: "fc", salida: conPL({ lt: LT }, () => F.ltPts("fc")) }, { k: "potencia", salida: conPL({ lt: LT }, () => F.ltPts("potencia")) }],
};

fs.writeFileSync(path.join(__dirname, "casos_forma.json"), JSON.stringify({ salida }, null, 1) + "\n", "utf8");
console.log("casos de forma escritos");
