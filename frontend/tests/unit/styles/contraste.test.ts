// @vitest-environment node
// Contraste WCAG de los colores de texto sobre fondo y tarjeta, en claro y oscuro.
import { describe, expect, it } from 'vitest';
import tema from '@/styles/theme.css?raw';
import css from '@/styles/tokens.css?raw';

const bloques = [...css.matchAll(/([^{}]+)\{([^{}]+)\}/g)].map(([, selector = '', cuerpo = '']) => ({
  selector,
  // «#fff» se alarga a «#ffffff»
  variables: Object.fromEntries(
    [...cuerpo.matchAll(/(--[a-z-]+):\s*#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b/g)].map((m) => [
      m[1],
      `#${m[2]?.length === 3 ? [...m[2]].map((c) => c + c).join('') : m[2]}`,
    ]),
  ),
}));

const luz = (hex: string) => {
  const [r = 0, g = 0, b = 0] = [1, 3, 5].map((i) => {
    const c = parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const contraste = (a: string, b: string) => {
  const [x, y] = [luz(a), luz(b)].sort((p, q) => q - p) as [number, number];
  return (x + 0.05) / (y + 0.05);
};

describe('temas', () => {
  const completos = bloques.filter((b) => b.variables['--bg']);

  it('hay tema claro y oscuro', () => {
    expect(completos.length).toBeGreaterThanOrEqual(2);
  });

  it.each(completos.map((b, i) => [i, b] as const))('el bloque %i tiene contraste suficiente', (_i, b) => {
    for (const fondo of ['--bg', '--card']) {
      expect(contraste(b.variables['--tx'] ?? '', b.variables[fondo] ?? '')).toBeGreaterThanOrEqual(4.5);
      expect(contraste(b.variables['--mut'] ?? '', b.variables[fondo] ?? '')).toBeGreaterThanOrEqual(4.5);
    }
  });

  it('respeta la reducción de movimiento', () => {
    expect(tema).toContain('prefers-reduced-motion');
  });
});
