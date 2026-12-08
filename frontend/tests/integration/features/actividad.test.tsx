import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { abrir, fixtures, fuenteFalsa } from '@/test/render';
import comparacion from '../../fixtures/completo/comparacion.json';
import type { Comparacion } from '@/api/types';

const filas = () => Array.from(document.querySelectorAll<HTMLElement>('main ul li > button'));
const lista = fixtures().vistas.views.actividad.lista;

describe('Actividad', () => {
  it('busca y ordena con lo que manda el backend', async () => {
    const usuario = userEvent.setup();
    abrir('/actividad');
    await waitFor(() => expect(filas().length).toBe(lista.length));
    await usuario.type(screen.getByLabelText('Buscar actividades'), 'no existe nada así');
    expect(screen.getByText('Nada que mostrar')).toBeVisible();
    await usuario.clear(screen.getByLabelText('Buscar actividades'));
    const orden = fixtures().vistas.views.actividad.periodos.find((p) => p.dias === 0)?.combos.all?.orden.dist ?? [];
    await usuario.selectOptions(screen.getByLabelText('Ordenar'), 'dist');
    const primera = lista.find((a) => a.id === orden[0]);
    expect(filas()[0]).toHaveTextContent(primera?.nombre ?? '');
  });

  it('abre la ficha en un diálogo y Escape la cierra', async () => {
    const usuario = userEvent.setup();
    abrir('/actividad');
    await waitFor(() => expect(filas().length).toBeGreaterThan(0));
    await usuario.click(filas()[0] as HTMLElement);
    expect(await screen.findByRole('dialog')).toBeVisible();
    await usuario.keyboard('{Escape}');
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
  });

  it('compara pidiendo el resultado a la API y lo enseña tal cual', async () => {
    const usuario = userEvent.setup();
    const resultado = comparacion.cuerpo as unknown as Comparacion;
    const comparar = vi.fn(() => Promise.resolve(resultado));
    abrir('/actividad', fuenteFalsa({ comparar }));
    await usuario.click(await screen.findByRole('button', { name: 'Comparar entrenamientos' }));
    const marcables = () => screen.getAllByRole('checkbox');
    const tipos = lista.map((a) => a.tipo);
    const i = tipos.findIndex((t) => tipos.filter((x) => x === t).length > 1);
    const j = tipos.indexOf(tipos[i] ?? null, i + 1);
    await usuario.click(marcables()[i] as HTMLElement);
    await usuario.click(marcables()[j] as HTMLElement);
    await usuario.click(screen.getByRole('button', { name: 'Comparar' }));
    const dialogo = await screen.findByRole('dialog');
    expect(comparar).toHaveBeenCalledTimes(1);
    for (const frase of resultado.resumen) expect(within(dialogo).getByText(frase)).toBeVisible();
  });

  it('sin conexión, comparar está desactivado con «Requiere conexión»', async () => {
    const comparar = vi.fn();
    abrir('/actividad', fuenteFalsa({ comparar, modo: 'snapshot' }));
    expect(await screen.findByRole('button', { name: /Requiere conexión/ })).toBeDisabled();
    expect(comparar).not.toHaveBeenCalled();
  });
});
