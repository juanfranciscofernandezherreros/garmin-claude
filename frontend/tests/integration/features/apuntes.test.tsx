// Notas y comidas: crear, editar, borrar con confirmación, errores conservando el borrador y sin conexión.
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '@/api/errors';
import { abrir, fuenteFalsa } from '@/test/render';
import { hoyIso } from '@/utils/dates';

function conNota(crear = vi.fn(() => Promise.resolve({}))) {
  const editar = vi.fn(() => Promise.resolve({}));
  const borrar = vi.fn(() => Promise.resolve({}));
  const listar = vi.fn(() => Promise.resolve([{ id: 7, fecha: '2026-12-01', texto: 'Texto inventado' }]));
  return { listar, crear, editar, borrar };
}

describe('Notas', () => {
  it('crea y vuelve a leer lo guardado', async () => {
    const usuario = userEvent.setup();
    const notas = conNota();
    abrir('/notas', fuenteFalsa({ notas }));
    await usuario.type(await screen.findByLabelText('Texto de la nota'), '  Nueva  ');
    await usuario.click(screen.getByRole('button', { name: 'Añadir nota' }));
    expect(notas.crear).toHaveBeenCalledWith({ fecha: hoyIso(), texto: 'Nueva' });
    await waitFor(() => expect(notas.listar).toHaveBeenCalledTimes(2));
    expect(screen.getByLabelText('Texto de la nota')).toHaveValue('');
  });

  it.each([
    ['validacion', 'El texto es demasiado largo.'],
    ['conflicto', 'Ya había cambiado.'],
    ['servidor', 'Error interno.'],
    ['sin_programa', 'No responde el programa del dashboard.'],
  ] as const)('con un error %s lo dice, no reintenta y conserva lo escrito', async (clase, mensaje) => {
    const usuario = userEvent.setup();
    const notas = conNota(vi.fn(() => Promise.reject(new ApiError(clase, mensaje))));
    abrir('/notas', fuenteFalsa({ notas }));
    await usuario.type(await screen.findByLabelText('Texto de la nota'), 'Borrador');
    await usuario.click(screen.getByRole('button', { name: 'Añadir nota' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(`No se ha guardado. ${mensaje}`);
    expect(screen.getByLabelText('Texto de la nota')).toHaveValue('Borrador');
    expect(notas.crear).toHaveBeenCalledTimes(1);
  });

  it('no envía un texto vacío', async () => {
    const usuario = userEvent.setup();
    const notas = conNota();
    abrir('/notas', fuenteFalsa({ notas }));
    await usuario.click(await screen.findByRole('button', { name: 'Añadir nota' }));
    expect(screen.getByRole('alert')).toHaveTextContent('Falta la fecha o el texto.');
    expect(notas.crear).not.toHaveBeenCalled();
  });

  it('edita, y cancelar no guarda', async () => {
    const usuario = userEvent.setup();
    const notas = conNota();
    abrir('/notas', fuenteFalsa({ notas }));
    await usuario.click(await screen.findByRole('button', { name: 'Editar' }));
    await usuario.click(screen.getByRole('button', { name: 'Cancelar' }));
    expect(notas.editar).not.toHaveBeenCalled();
    await usuario.click(screen.getByRole('button', { name: 'Editar' }));
    const campo = screen.getAllByLabelText('Texto de la nota')[1] as HTMLElement;
    await usuario.clear(campo);
    await usuario.type(campo, 'Cambiado');
    await usuario.click(screen.getByRole('button', { name: 'Guardar' }));
    expect(notas.editar).toHaveBeenCalledWith(7, { texto: 'Cambiado' });
  });

  it('solo borra tras confirmar', async () => {
    const usuario = userEvent.setup();
    const notas = conNota();
    abrir('/notas', fuenteFalsa({ notas }));
    await usuario.click(await screen.findByRole('button', { name: 'Borrar' }));
    await usuario.click(screen.getByRole('button', { name: 'Cancelar' }));
    expect(notas.borrar).not.toHaveBeenCalled();
    await usuario.click(screen.getByRole('button', { name: 'Borrar' }));
    const dialogo = screen.getByRole('dialog');
    await usuario.click(Array.from(dialogo.querySelectorAll('button')).at(-1) as HTMLElement);
    expect(notas.borrar).toHaveBeenCalledWith(7);
  });

  it('sin conexión no pide ni ofrece escribir', async () => {
    const notas = conNota();
    abrir('/notas', fuenteFalsa({ notas, modo: 'snapshot' }));
    expect(await screen.findByText('Requiere conexión')).toBeVisible();
    expect(screen.queryByRole('button', { name: 'Añadir nota' })).toBeNull();
    expect(notas.listar).not.toHaveBeenCalled();
  });
});

describe('Agenda de comidas', () => {
  it('conserva el borrador si falla y al cambiar de pestaña', async () => {
    const usuario = userEvent.setup();
    const crear = vi.fn(() => Promise.reject(new ApiError('sin_base', 'Sin base.')));
    const comidas = { listar: vi.fn(() => Promise.resolve([])), crear, editar: vi.fn(), borrar: vi.fn() };
    abrir('/nutricion', fuenteFalsa({ comidas }));
    await usuario.type(await screen.findByLabelText('Qué has comido'), 'Arroz inventado');
    await usuario.click(screen.getByRole('button', { name: 'Añadir' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Sin base.');
    const secciones = within(screen.getByRole('navigation', { name: 'Secciones' }));
    await usuario.click(secciones.getByRole('link', { name: 'Hoy' }));
    await usuario.click(secciones.getByRole('link', { name: 'Nutrición' }));
    expect(await screen.findByLabelText('Qué has comido')).toHaveValue('Arroz inventado');
  });
});
