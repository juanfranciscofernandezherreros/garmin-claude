// Respuestas vacías o a medias: cada pestaña sigue en pie, y lo ausente no se convierte en cero.
import { screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import type { VistasRespuesta } from '@/api/types';
import { abrir, fixtures, fuenteFalsa } from '@/test/render';
import { hoyIso } from '@/utils/dates';

const texto = () => document.querySelector('main')?.textContent ?? '';
const MALO = /\b(undefined|NaN|null)\b|\[object Object\]/;

function con(cambio: (v: VistasRespuesta['views']) => void, ruta: string) {
  const f = fixtures();
  cambio(f.vistas.views);
  return abrir(ruta, fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
}

const pintada = async () => {
  await waitFor(() => expect(document.querySelector('main h2')).not.toBeNull());
  expect(texto()).not.toMatch(MALO);
};

describe('datos mínimos', () => {
  it.each(['hoy', 'resumen', 'agenda', 'forma', 'actividad', 'plan', 'articulos', 'nutricion', 'peso'])(
    '%s se pinta sin valores sin definir',
    async (ruta) => {
      abrir(`/${ruta}`, fuenteFalsa({}, 'minimo'));
      await waitFor(() => expect(texto().length).toBeGreaterThan(30));
      expect(texto()).not.toMatch(MALO);
    },
  );
});

describe('partes ausentes', () => {
  it('Resumen sin análisis lo dice', async () => {
    con((v) => {
      v.resumen = null;
    }, '/resumen');
    expect(await screen.findByText('No hay resumen disponible.')).toBeVisible();
  });

  it('Hoy sin comida recomendada', async () => {
    con((v) => {
      v.comidaHoy = null;
    }, '/hoy');
    await pintada();
  });

  it('Forma sin umbral, VO2, predicciones, estado, marcas ni zapatillas', async () => {
    con((v) => {
      Object.assign(v.forma, { zapatillas: null, estado: null, equilibrio: null, umbral: null, vo2: null });
      Object.assign(v.forma, { pred: null, marcas: [], salud30: [], pasos30: [] });
    }, '/forma');
    await pintada();
  });

  it('Nutrición sin calendario de menús', async () => {
    con((v) => {
      v.calendarioComidas = null;
    }, '/nutricion');
    await pintada();
  });
});

describe('Nutrición', () => {
  it('dice el tipo de día y sus calorías tal como los manda el backend, sin repetir «día»', async () => {
    const hoy = hoyIso();
    con((v) => {
      const base = Object.values(v.calendarioComidas?.dias ?? {})[0];
      if (v.calendarioComidas && base?.comida) {
        v.calendarioComidas.dias[hoy] = {
          ...base,
          comida: { ...base.comida, tipo: 'Día duro', kp: [['2700–2800 kcal', 'Calorías']] },
        };
      }
    }, '/nutricion');
    await waitFor(() => expect(texto()).toContain('el plan recomienda un día duro (2700–2800 kcal)'));
  });
});

describe('ficha de actividad', () => {
  it('un 0 es un 0 y un hueco es «sin datos»', async () => {
    const id = '1004';
    const fuente = fuenteFalsa();
    const real = fuente.ficha;
    fuente.ficha = vi.fn(async (n: number, signal?: AbortSignal) => {
      const r = structuredClone(await real(n, signal));
      r.detalle.s = { t: [0, 60, 120], hr: [0, null, 150] } as NonNullable<typeof r.detalle.s>;
      return r;
    });
    abrir(`/actividad?actividad=${id}`, fuente);
    const ficha = await screen.findByRole('dialog');
    await waitFor(() => expect(ficha.textContent).toContain('0 bpm'));
    expect(ficha.textContent).toContain('sin datos');
    expect(ficha.textContent).toContain('150 bpm');
    expect(ficha.textContent).not.toMatch(MALO);
  });
});
