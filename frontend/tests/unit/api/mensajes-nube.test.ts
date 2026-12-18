// Spec 0108: en la nube (https) los avisos no nombran lanzadores del PC; en el PC nombran abrir_dashboard.py.
import { afterEach, describe, expect, it } from 'vitest';
import { comoApiError, errorDeRespuesta, sinPrograma, tituloSinPrograma } from '@/api/errors';

const original = window.location;

function con(protocolo: 'https:' | 'http:') {
  Object.defineProperty(window, 'location', { configurable: true, value: { ...original, protocol: protocolo } });
}

afterEach(() => {
  Object.defineProperty(window, 'location', { configurable: true, value: original });
});

describe('mensajes de la nube y del PC (spec 0108)', () => {
  it('en la nube: el servidor no responde, sin .bat ni programa', () => {
    con('https:');
    expect(sinPrograma()).toBe('El servidor no responde. Vuelve a intentarlo en unos minutos.');
    expect(tituloSinPrograma()).toBe('El servidor no responde');
    expect(comoApiError(new Error('x')).message).not.toMatch(/\.bat|programa|abrir_dashboard/);
    expect(errorDeRespuesta(502, '<html>').message).toBe(sinPrograma());
  });

  it('en el PC: nombra el lanzador nuevo, nunca un .bat', () => {
    con('http:');
    expect(sinPrograma()).toContain('abrir_dashboard.py');
    expect(sinPrograma()).not.toContain('.bat');
    expect(tituloSinPrograma()).toBe('No responde el programa del dashboard');
  });
});
