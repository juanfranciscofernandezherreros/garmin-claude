// Captura de referencia del resto de ui/plan.js (spec 0089, T015): qué hacer, tarjeta de Hoy, semanas y fases,
// cumplimiento y coherencia. DATOS SINTÉTICOS. Se ejecuta antes del traslado.
//   node backend/tests/golden/capturar_plan_resto.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const FICHEROS = ["formato.js", "tipos.js", "plan.js"];
const codigo = FICHEROS.map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const copia = o => JSON.parse(JSON.stringify(o === undefined ? null : o));

const CLAVES = ["end", "gym_L", "gym_intro", "gym_alarma", "px", "px_zara", "bk_dif", "bk_cycling", "hx_endurance",
  "x_caminata", "x", "e_regenerativo", "e_regenerativo_core", "e_activacion_opcional", "e_activacion", "q_pendiente",
  "q_sin_detalle", "e_rodaje", "e_rectas", "e_fuerza", "e_funcional", "l_tirada", "l_bloque", "l_ondulado", "l_bajadas",
  "l_hidratacion", "hx_strong19", "hx_gap", "hx_up", "hx_soft", "hx_full", "str_semana", "r_otra", "descanso"];
const HUECOS = "{km}|{rutina}|{lite}|{rectas}|{m}|{porque}|{clase}|{cuestas}|{label}|{otro}";
const sesiones = Object.fromEntries(CLAVES.map(k => [k, [[k, HUECOS]]]));
sesiones.descanso = [["descanso", "Mañana: {manana}. Miércoles: {miercoles}. Jueves: {jueves}. Sábado: {sabado}."]];
const TEXTOS = {
  sesiones,
  frases: { gym_lite: "ligero", rectas_defecto: "4 x 80", hx_soft_descarga: "descarga", hx_soft_carrera: "carrera",
    hx_soft_carga: "carga", hx_full_dif: "dif: {clase}", hx_full: "completa" },
  gimnasio: { A: [["Press", "3x8"]], B: [["Remo", "4x8"]], L: [["Plancha", "3x30s"]] },
  fuerza_casa: [["Sentadilla", "3x10"], ["Puente", "2x12"]],
  carreras: { "Zara ficticia": [["Zara", "estrategia"]] },
  zara_km: [["5:30", "0:00", "objetivo 1:11"]],
  objetivo: { media: "1:59", texto: "Objetivo ficticio.", retiradas: ["Carrera retirada"] },
  bloques: [
    { desde: "2099-03-02", hasta: "2099-03-08", nombre: "base", texto: "Base inventada." },
    { desde: "2099-03-09", hasta: "2099-03-22", nombre: "carrera", texto: "Carrera inventada." },
  ],
  semana_tipo: "Semana tipo ficticia.",
  sin_deficit: [],
};
const semana = (n, lunes, extra) => ({ n, lunes, fase: "Base", km: 30, larga: 12, clave: "Mié: series", cuestas: "Sin cuestas", carrera: "", ...extra });
const PLAN = {
  textos: TEXTOS,
  races: [{ fecha: "2099-03-15", nombre: "Carrera ficticia", distancia: "10", provisional: 0 }],
  weeks: [semana(6, "2099-03-02", {}), semana(3, "2099-03-09", { fase: "Competición", larga: 0, carrera: "Carrera ficticia" }),
    semana(9, "2099-03-16", { km: 40, larga: 18, cuestas: "Mar: 6 x 100. 5 km a ritmo de media, +200 m y bajada controlada" })],
  detail: { 6: [["Calentamiento", "10 min"]] },
  dias: {},
};

function cargar(PL, D, extra = "") {
  const ctx = vm.createContext({ PL: copia(PL), D: copia(D) });
  vm.runInContext(codigo + "\n;globalThis.F={steps,huecosDelCalendario,dayPlan,sesionHecha,hechasDelDia,textoHecha,tarjetaHoy,"
    + "kmPlanSemana,semanaActualPlan,macro,subtituloFase,wkTag,diaMes,coherencia,esClub,carrerasPorDia,kmAKm,cumplimientoDatos,"
    + "textos:()=>({fases:FASES_PLAN,objetivo:OBJETIVO_PLAN,semanaTipo:SEMANA_TIPO,meses:MESES_PLAN})};" + extra, ctx);
  return ctx.F;
}

// ---- Qué hacer en cada sesión ----
const wk = n => ({ ...PLAN.weeks[2], n });
const casosPasos = [];
const caso = (p, semanaDe = wk(9)) => casosPasos.push({ p, wk: semanaDe });
caso({ t: "end", label: "Resistencia" });
caso({ t: "q", label: "Propio", st: [["A", "b {km}"]] });
caso({ t: "q", label: "Lista vacia", st: [] });
for (const v of ["A", "B", "L"]) for (const lite of [true, false]) caso({ t: "gym", label: "Fuerza", v, lite });
caso({ t: "px", label: "Pilates Zara" });
caso({ t: "px", label: "Pilates" });
caso({ t: "bk", label: "DIF suave" });
caso({ t: "bk", label: "Cycling" });
caso({ t: "hx", label: "Endurance", fv: "soft" });
caso({ t: "x", label: "Caminata larga" });
caso({ t: "x", label: "Libre" });
caso({ t: "e", label: "Rodaje regenerativo" });
caso({ t: "e", label: "Rodaje regenerativo + Core" });
caso({ t: "e", label: "Activación opcional" });
caso({ t: "e", label: "Activación corta" });
caso({ t: "q", label: "Series", locked: true });
caso({ t: "q", label: "Series" }, { ...wk(9), n: 6 });
caso({ t: "q", label: "Series sin detalle" });
caso({ t: "e", label: "Rodaje fácil + rectas", km: 8.5, w: 9 });
caso({ t: "e", label: "Rodaje fácil + rectas y fuerza", km: 8, w: 4 });
caso({ t: "e", label: "Rodaje suave rectas", km: 5 }, { ...wk(9), cuestas: "Nada" });
caso({ t: "l", label: "Tirada", km: 18 });
caso({ t: "l", label: "Tirada", km: 12 }, { ...wk(9), cuestas: "Llana" });
caso({ t: "hx", label: "Strong", fv: "strong19" });
caso({ t: "hx", label: "GAP", fv: "gap" });
caso({ t: "hx", label: "Superior", fv: "up" });
for (const w of [8, 3, 5]) caso({ t: "hx", label: "Funcional suave", fv: "soft", w });
caso({ t: "hx", label: "Funcional DIF: fuerte" });
caso({ t: "hx", label: "Funcional completo" });
caso({ t: "str", label: "Fuerza en casa" }, wk(4));
caso({ t: "str", label: "Fuerza en casa" }, wk(9));
caso({ t: "r", label: "10K Zara ficticia" });
caso({ t: "r", label: "Otra carrera" });
caso({ t: "rest", label: "Descanso" });
const F = cargar(PLAN, []);
const pasos = casosPasos.map(c => ({ ...c, salida: copia(F.steps(copia(c.p), copia(c.wk))) }));
const huecos = ["2099-03-02", "2099-03-03", "2099-03-07", "2099-03-08", "2099-03-22"].map(fecha => ({
  fecha, huecos: copia(F.huecosDelCalendario(fecha, F.dayPlan())),
  salida: copia(F.steps({ t: "rest", label: "Descanso" }, copia(wk(9)), fecha)),
}));

// ---- Actividades: tarjeta de Hoy, cumplimiento y carreras por día ----
const act = (startTimeLocal, type, distance, extra) => ({ startTimeLocal, type, distance, duration: 1800, activityName: "", ...extra });
const D = [
  act("2099-03-03 19:00:00", "running", 8000, { activityName: "Rodaje" }),
  act("2099-03-03 07:00:00", "strength_training", 0, { duration: null }),
  act("2099-03-04 19:00:00", "treadmill_running", 3000, {}),
  act("2099-03-07 09:00:00", "running", 11000, {}),
  act("2099-03-09 19:00:00", "tipo_desconocido", null, {}),
  act("2099-03-15 09:00:00", "running", 10050, { duration: 3300 }),
  act("2099-03-15 12:00:00", "running", 1000, {}),
  act("2099-03-21 09:00:00", "running", 6000, {}),
];
const A = cargar(PLAN, D);
const M = A.dayPlan();
const tarjeta = ["2099-03-02", "2099-03-03", "2099-03-05", "2099-03-15", "2099-03-22"].map(hoy => ({
  hoy, salida: copia(A.tarjetaHoy(hoy, M)), hechas: copia(A.hechasDelDia(hoy)), textos: A.hechasDelDia(hoy).map(A.textoHecha),
  hecha: A.sesionHecha(M[hoy], A.hechasDelDia(hoy)),
}));
const cumplimiento = ["2099-03-01", "2099-03-04", "2099-03-08", "2099-03-16", "2099-03-30"].map(hoy => ({ hoy, salida: copia(A.cumplimientoDatos(hoy)) }));
const carreras = copia(A.carrerasPorDia());

// ---- Semanas, fases y textos ----
const semanas = ["2099-03-02", "2099-03-08", "2099-03-11", "2099-03-22", "2099-03-23", "2099-02-01"].map(hoy => ({
  hoy, salida: copia(A.semanaActualPlan(hoy)), macro: A.macro(hoy), subtitulo: A.subtituloFase(hoy, PLAN.weeks[0]),
  sinSemana: A.subtituloFase(hoy, null), diaMes: A.diaMes(hoy),
}));
const km = ["2099-03-02", "2099-03-09", "2099-03-23", "2099-09-07"].map(lunes => ({ lunes, salida: A.kmPlanSemana(lunes, M) }));
const etiquetas = PLAN.weeks.map(A.wkTag);
const sesionesVarias = [null, { t: "q", label: "Series con el Club" }, { t: "r", label: "Carrera Zara" }, { t: "e", label: "Clubman" }]
  .map(p => ({ p, club: A.esClub(p), kmAKm: p ? A.kmAKm(p) : null }));

// ---- Coherencia ----
const variantes = {};
variantes.base = copia(PLAN);
variantes.rota = copia(PLAN);
variantes.rota.weeks[0].fase = "Fase inventada";
variantes.rota.weeks[1].km = 99;
variantes.rota.weeks[2].larga = 5;
variantes.rota.textos.bloques = [{ desde: "2099-03-04", hasta: "2099-03-06", nombre: "uno", texto: "" },
  { desde: "2099-03-10", hasta: "2099-03-12", nombre: "dos", texto: "Va la CARRERA RETIRADA con objetivo de 1:45" }];
variantes.rota.textos.objetivo.texto = "El objetivo es 2:05; el objetivo 1:59 vale.";
variantes.rota.weeks[2].clave = "Mié: objetivo 1:50";
variantes.rota.dias = { "2099-03-17": { t: "q", label: "Ensayo de la carrera retirada", km: 0, st: [["a", "objetivo en 1:55"]] } };
variantes.sin_bloques = copia(PLAN);
variantes.sin_bloques.textos.bloques = [];
const coherencia = Object.entries(variantes).map(([nombre, PL]) => {
  const C = cargar(PL, []);
  return { nombre, PL, salida: ["2099-03-01", "2099-03-17", "2099-04-01"].map(hoy => ({ hoy, errores: copia(C.coherencia(hoy)) })) };
});

const salida = { plan: PLAN, D, pasos, huecos, tarjeta, cumplimiento, carreras, semanas, km, etiquetas, textos: copia(A.textos()), sesiones: sesionesVarias, coherencia };
fs.writeFileSync(path.join(__dirname, "casos_plan_resto.json"), JSON.stringify(salida, null, 1) + "\n", "utf8");
console.log("casos escritos:", pasos.length, "sesiones;", coherencia.map(c => c.salida.map(s => s.errores.length).join("/")).join(" "));
