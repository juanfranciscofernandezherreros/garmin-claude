// El snapshot incrustado: válido, antiguo, incompleto o ausente. Nunca crea peticiones.
import { screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { crearFuente, ID_SNAPSHOT } from '@/app/config';
import { fuenteSnapshot, leerSnapshot } from '@/data/snapshot';
import { abrir, fixtures } from '@/test/render';

const documento = (contenido?: string) => {
  const doc = document.implementation.createHTMLDocument('x');
  if (contenido !== undefined) {
    const s = doc.createElement('script');
    s.type = 'application/json';
    s.id = ID_SNAPSHOT;
    s.textContent = contenido;
    doc.body.append(s);
  }
  return doc;
};

describe('snapshot', () => {
  it('válido: se usa sin conexión y dice cuándo se generó', () => {
    const f = fixtures();
    const fuente = crearFuente(documento(JSON.stringify(f)));
    expect(fuente.modo).toBe('snapshot');
    expect(fuente.generado).toBe(f.dashboard.generated_at);
  });

  it('antiguo: se muestra con su fecha y sin hacer peticiones', async () => {
    const pedir = vi.spyOn(globalThis, 'fetch');
    const f = fixtures();
    f.dashboard.generated_at = '2020-01-02T09:05:00+01:00';
    abrir('/hoy', fuenteSnapshot(f));
    expect(await screen.findByText(/datos guardados el 02\/01\/2020/)).toBeVisible();
    expect(pedir).not.toHaveBeenCalled();
  });

  it('incompleto o roto: no se acepta', () => {
    expect(() => leerSnapshot('{"dashboard":{}}')).toThrow('incompleto');
    expect(() => crearFuente(documento('{'))).toThrow();
  });

  it('ausente: la página conectada habla con la API local', () => {
    expect(crearFuente(documento()).modo).toBe('conectado');
  });
});
