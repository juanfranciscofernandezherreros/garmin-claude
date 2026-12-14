// Qué enseñan las pestañas de consulta: lo que llega de la API, sin recalcular y sin interpretar HTML.
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '@/api/errors';
import { abrir, fixtures, fuenteFalsa } from '@/test/render';

const texto = () => document.querySelector('main')?.textContent ?? '';

describe('estados comunes', () => {
  it('con la base caída lo dice con claridad y permite reintentar', async () => {
    const vistas = vi.fn(() => Promise.reject(new ApiError('sin_base', 'no se puede conectar con la base local')));
    abrir('/hoy', fuenteFalsa({ vistas, estado: vistas }));
    expect(await screen.findByRole('heading', { name: 'La base de datos no está disponible' })).toBeVisible();
    expect(screen.getByRole('button', { name: 'Reintentar' })).toBeVisible();
  });
});

describe('Artículos', () => {
  it('pinta el texto como texto: nada de HTML del contenido', async () => {
    const f = fixtures();
    f.vistas.views.articulos = [
      {
        id: 'a',
        titulo: 'Título <img src=x>',
        fecha: '2026-12-01',
        resumen: 'r',
        bloques: [
          { tipo: 'parrafo', texto: '<script>alert(1)</script>' },
          { tipo: 'tabla', cabecera: ['Uno', 'Dos'], filas: [['x'.repeat(500), 'y']] },
        ],
      } as (typeof f.vistas.views.articulos)[number],
    ];
    abrir('/articulos/a', fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
    await screen.findByText('<script>alert(1)</script>');
    expect(document.querySelector('main script, main img')).toBeNull();
  });
});

describe('Plan', () => {
  it('pone en negrita los «<b>» del objetivo sin interpretar otro HTML', async () => {
    const f = fixtures();
    f.vistas.views.planPestana.objetivo = 'Correr la <b>media</b> <i>sin prisa</i>';
    abrir('/plan', fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
    expect((await screen.findByText('media')).tagName).toBe('B');
    expect(texto()).toContain('Correr la media <i>sin prisa</i>');
    expect(document.querySelector('main i')).toBeNull();
  });

  it('enseña los textos y ritmos del backend y abre la sesión sin cambiarla', async () => {
    const usuario = userEvent.setup();
    const p = fixtures().vistas.views;
    // El calendario marca el día del reloj: se fija en el de los datos inventados para que no dependa de cuándo se pase.
    vi.useFakeTimers({ toFake: ['Date'], now: new Date(`${p.hoy}T12:00`) });
    try {
      abrir('/plan');
      await screen.findByText(p.planPestana.objetivo);
      for (const r of p.planPestana.ritmos) expect(texto()).toContain(r.ritmo);
      const dia = document.querySelector<HTMLElement>('button[aria-current="date"]');
      await usuario.click(dia as HTMLElement);
      const hoy = p.agenda.find((d) => d.fecha === p.hoy);
      expect(hoy?.pasos[0]?.texto).toBeTruthy();
      expect(await screen.findByRole('dialog')).toHaveTextContent(hoy?.pasos[0]?.texto ?? '');
    } finally {
      vi.useRealTimers();
    }
  });
});

describe('Peso', () => {
  it('muestra «–» en lo que no se midió y la diferencia que manda el backend', async () => {
    const f = fixtures();
    const peso = f.vistas.views.peso;
    const primera = peso.historial?.[0];
    if (primera) primera.agua = null;
    abrir('/peso', fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
    await screen.findByText('Historial de la báscula');
    expect(texto()).toContain('–');
    expect(texto()).not.toMatch(/null|NaN/);
  });

  it('sin mediciones explica qué hacer', async () => {
    const f = fixtures();
    f.vistas.views.peso = { vacio: true, proxima: '2026-12-14', aviso: 'Aún no hay mediciones.' };
    abrir('/peso', fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
    expect(await screen.findByText('Aún no hay mediciones.')).toBeVisible();
  });
});

describe('Agenda', () => {
  it('carga más días de 30 en 30', async () => {
    const usuario = userEvent.setup();
    const f = fixtures();
    const base = f.vistas.views.agendaDias.dias[0];
    if (!base) throw new Error('el fixture no trae días');
    f.vistas.views.agendaDias.dias = Array.from({ length: 45 }, (_, i) => ({
      ...base,
      fecha: new Date(Date.UTC(2026, 11, 8 - i)).toISOString().slice(0, 10),
      dl: `Día inventado ${i}`,
    }));
    abrir('/agenda', fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
    await screen.findByText('Día inventado 0');
    expect(screen.queryByText('Día inventado 40')).toBeNull();
    await usuario.click(screen.getByRole('button', { name: 'Ver 30 días más' }));
    await waitFor(() => expect(screen.getByText('Día inventado 40')).toBeInTheDocument());
  });
});

describe('Resumen', () => {
  it('no repite el umbral de lactato, que es de Forma', async () => {
    abrir('/resumen', fuenteFalsa());
    await screen.findByText('A vigilar');
    expect(screen.queryByText('Umbral de lactato')).toBeNull();
  });
});
