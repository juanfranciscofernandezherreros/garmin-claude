import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { PESTANAS } from '@/app/tabs';
import { abrir, fuenteFalsa } from '@/test/render';

const cargada = () => waitFor(() => expect(document.querySelector('[role="status"] .sr-only')).toBeNull());

describe('navegación', () => {
  it('recorre las diez pestañas sin sincronizar ni repetir consultas', async () => {
    const usuario = userEvent.setup();
    const { fuente } = abrir('/hoy');
    await cargada();
    for (const p of PESTANAS) {
      await usuario.click(
        within(screen.getByRole('navigation', { name: 'Secciones' })).getByRole('link', { name: p.nombre }),
      );
      await cargada();
      expect(window.location.hash).toBe(`#/${p.ruta}`);
      expect(document.querySelector('main')?.textContent).not.toMatch(/undefined|NaN|\[object/);
    }
    expect(fuente.vistas).toHaveBeenCalledTimes(1);
    expect(fuente.dashboard).toHaveBeenCalledTimes(1);
    expect(fuente.sincronizar).not.toHaveBeenCalled();
  });

  it.each(PESTANAS.map((p) => p.ruta))('con datos mínimos, %s se pinta sin errores', async (ruta) => {
    abrir(`/${ruta}`, fuenteFalsa({}, 'minimo'));
    await cargada();
    expect(document.querySelector('main')?.textContent).not.toMatch(/undefined|NaN|\[object/);
  });

  it('una dirección desconocida lleva a Hoy', async () => {
    abrir('/no-existe');
    await waitFor(() => expect(window.location.hash).toBe('#/hoy'));
  });
});
