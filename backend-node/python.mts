// Reglas de Python que la API TypeScript tiene que reproducir para dar lo mismo que FastAPI (spec 0103, T002).

// Caracteres que `str.strip()` de Python quita: los de `str.isspace()`. No coincide con `String.trim()`, que
// quita U+FEFF y no quita U+001C–U+001F ni U+0085.
const ESPACIO_PYTHON =
  "\t\n\v\f\r\x1c\x1d\x1e\x1f \x85\xa0                　";

export function quitarEspacios(texto: string) {
  let inicio = 0;
  let fin = texto.length;
  while (inicio < fin && ESPACIO_PYTHON.includes(texto[inicio])) inicio++;
  while (fin > inicio && ESPACIO_PYTHON.includes(texto[fin - 1])) fin--;
  return texto.slice(inicio, fin);
}

// `round(x, 1)` de Python: redondea el valor binario exacto y, en un empate exacto, al par. `toFixed` también
// parte del valor exacto pero desempata hacia arriba (72.25 → 72.3 en JS, 72.2 en Python).
export function redondear1(x: number) {
  if (!Number.isFinite(x)) return x;
  const aproximado = Number(x.toFixed(1));
  // toFixed(100) da el valor exacto del double: sus decimales son finitos y caben de sobra.
  const [, decimales = ""] = Math.abs(x).toFixed(100).split(".");
  if (!/^\d50*$/.test(decimales)) return aproximado;
  const primero = Number(decimales[0]);
  if (primero % 2 === 0) return Math.trunc(x * 10) / 10 || 0;
  return aproximado;
}
