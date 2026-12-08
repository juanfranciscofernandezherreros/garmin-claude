// Captura de referencia de ui/articulos.js y ui/resumen.js (spec 0089, T015, paso 11).
//   node backend/tests/golden/capturar_articulos.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const UI = path.resolve(__dirname, "..", "..", "..", "ui");
const FICHEROS = ["formato.js", "tipos.js", "plan.js", "salud.js", "resumen.js", "forma.js", "actividad.js", "agenda.js", "nutricion.js", "articulos.js"];
const codigo = FICHEROS.map(f => fs.readFileSync(path.join(UI, f), "utf8")).join("\n;\n");
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, "referencia.json"), "utf8"));
const limpio = o => JSON.parse(JSON.stringify(o, (k, v) => (v === undefined ? null : v)));

const ARTICULOS = [
  { id: "a-tiradas", titulo: "Tiradas largas", fecha: "2026-11-20", resumen: "Cómo hacer la tirada larga.",
    bloques: [
      { tipo: "apartado", texto: "Qué es" },
      { tipo: "parrafo", texto: "Una tirada larga a ritmo cómodo." },
      { tipo: "lista", elementos: ["Calentar", "Ritmo suave"] },
      { tipo: "tabla", cabecera: ["Semana", "Km"], filas: [["1", "10"], ["2", "12"]] },
      { tipo: "fechas", titulo: "Tiradas previstas", buscar: "Tirada larga" },
    ] },
  { id: "a-calidad", titulo: "Series", fecha: "2026-12-01", resumen: "Series de calidad.",
    bloques: [{ tipo: "fechas", titulo: "Series", buscar: "Series|Tempo", desde: "2099-03-10" }, { tipo: "parrafo", texto: "Texto." }] },
  { id: "a-empate", titulo: "Empate primero", fecha: "2026-11-20", resumen: "Mismo día.", bloques: [{ tipo: "parrafo", texto: "x" }] },
  { id: "a-sin-fechas", titulo: "Sin fechas", fecha: "2026-10-01", resumen: "Nada.", bloques: [{ tipo: "fechas", titulo: "Vacío", buscar: "zzz_no_existe" }] },
];

const VOLS = {
  enCurso: [[ "2026-10-05", 20, 22 ], [ "2026-10-12", 25, 25 ], [ "2026-10-19", 30, 28 ], [ "2026-10-26", 18, 30 ], [ "2026-11-02", 35, 35 ], [ "2026-11-09", 40, 36 ], [ "2026-11-16", 38, 38 ], [ "2026-11-23", 41, 40 ], [ "2026-11-30", 12, 42 ], [ "2026-12-07", null, 30 ], [ "2026-12-14", null, 33 ], [ "2026-12-21", null, null ] ],
  cursoSuperado: [[ "2026-10-05", 20, 22 ], [ "2026-10-12", 25, 25 ], [ "2026-10-19", 30, 28 ], [ "2026-10-26", 18, 30 ], [ "2026-11-02", 35, 35 ], [ "2026-11-09", 40, 36 ], [ "2026-11-16", 38, 38 ], [ "2026-11-23", 41, 40 ], [ "2026-11-30", 45, 42 ], [ "2026-12-07", null, 30 ], [ "2026-12-14", null, null ], [ "2026-12-21", null, 30 ]],
  sinPlanCurso: [[ "2026-11-30", 12, null ], [ "2026-12-07", null, 30 ], [ "2026-12-14", null, null ]],
  todasNulas: [[ "2026-12-07", null, null ], [ "2026-12-14", null, 33 ]],
};

const PL = limpio(ref.PL);
PL.textos.articulos = ARTICULOS;
PL.dias = Object.assign({}, PL.dias, {
  "2099-03-03": { t: "l", label: "Tirada larga de prueba", km: 14, w: 0 },
  "2099-03-11": { t: "q", label: "Series de prueba", km: 8, w: 0 },
});
const ctx = vm.createContext({ PL });
vm.runInContext(codigo + "\n;globalThis.G={articulos,diasQueEncajan,articuloVista,volBarras};", ctx);
const G = ctx.G;

const salida = { articulos: limpio(G.articulos()), vistas: {}, diasQueEncajan: {}, volBarras: {} };
for (const a of ARTICULOS) salida.vistas[a.id] = limpio(G.articuloVista(a.id));
salida.vistas["no-existe"] = limpio(G.articuloVista("no-existe"));
salida.diasQueEncajan.tirada = limpio(G.diasQueEncajan("Tirada larga", null, limpio(vm.runInContext("dayPlan()", ctx))));
for (const [nombre, vol] of Object.entries(VOLS)) salida.volBarras[nombre] = limpio(G.volBarras(vol));
fs.writeFileSync(path.join(__dirname, "casos_articulos.json"), JSON.stringify({ ARTICULOS, VOLS, salida }, null, 1) + "\n", "utf8");
console.log("articulos", salida.articulos.length, "vistas", Object.keys(salida.vistas).length, "volBarras", Object.keys(salida.volBarras).length);
