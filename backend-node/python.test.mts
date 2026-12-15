import { test } from "node:test";
import assert from "node:assert/strict";
import { quitarEspacios, redondear1 } from "./python.mts";

// Valores esperados obtenidos con Python 3.14 del .venv (spec 0103, T002).
test("round(x, 1) de Python, con empate al par", () => {
  const casos: [number, number][] = [
    [72.25, 72.2],
    [72.35, 72.3],
    [72.75, 72.8],
    [72.45, 72.5],
    [70, 70],
    [64.04, 64],
    [249.95, 249.9],
    [29.95, 29.9],
    [0.25, 0.2],
    [-72.25, -72.2],
  ];
  for (const [entrada, esperado] of casos)
    assert.equal(redondear1(entrada), esperado, String(entrada));
});

test("str.strip() de Python", () => {
  assert.equal(quitarEspacios("  hola \n"), "hola");
  assert.equal(quitarEspacios("﻿"), "﻿");
  assert.equal(quitarEspacios("\x1chola\x85"), "hola");
  assert.equal(quitarEspacios("　a　"), "a");
  assert.equal(quitarEspacios(" "), "");
});
