import { screen, waitFor, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { abrir, fuenteFalsa } from '@/test/render';

const cargada = () => waitFor(() => expect(document.querySelector('[role="status"] .sr-only')).toBeNull());

describe('Hoy (spec 0094)', () => {
  it('enseña los seis indicadores, la semana actual y la próxima competición', async () => {
    abrir('/hoy');
    await cargada();
    const kpi = await screen.findByRole('region', { name: 'Indicadores de hoy' });
    for (const t of ['VO₂ máx', 'VFC nocturna', 'Body Battery', 'Carga aguda', 'Recuperación', 'Sueño'])
      expect(within(kpi).getByRole('heading', { name: t })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: /Semana actual/ })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Próxima competición' })).toBeInTheDocument();
    expect(document.querySelector('main')?.textContent).not.toMatch(/undefined|NaN|\[object/);
  });

  it('con datos mínimos dice «Sin datos» en vez de inventar cifras', async () => {
    abrir('/hoy', fuenteFalsa({}, 'minimo'));
    await cargada();
    const kpi = await screen.findByRole('region', { name: 'Indicadores de hoy' });
    expect(within(kpi).getAllByText('Sin datos').length).toBeGreaterThan(0);
    expect(kpi.textContent).not.toMatch(/undefined|NaN/);
  });
});
