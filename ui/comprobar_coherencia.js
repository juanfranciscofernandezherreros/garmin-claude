// Comprobación de coherencia (spec 0063): ejecuta coherencia() de ui/plan.js sobre el plan que llega por la entrada.
// Lo usa comprobar.py. Escribe una lista JSON de contradicciones. Node, sin dependencias.
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const E = JSON.parse(fs.readFileSync(0, "utf8"));
const codigo = ["formato.js", "tipos.js", "plan.js"].map(f => fs.readFileSync(path.join(__dirname, f), "utf8")).join("\n;\n");
const errores = vm.runInNewContext(codigo + "\n;coherencia(E.hoy||iso(new Date()))", { PL: E.PL, D: [], E }, { filename: "coherencia" });
process.stdout.write(JSON.stringify(errores));
