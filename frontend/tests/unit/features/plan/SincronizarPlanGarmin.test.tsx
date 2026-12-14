// Spec 0100 (T032): sin confirmar no se escribe y un doble clic no envía dos veces. Datos inventados.
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Providers } from '@/app/providers';
import * as api from '@/features/plan/api';
import { SincronizarPlanGarmin } from '@/features/plan/SincronizarPlanGarmin';
import { fuenteFalsa } from '@/test/render';

vi.mock('@/features/plan/api');

const operacion: api.Operacion = {
  id: 'o1',
  diferenciaId: 'd1',
  accion: 'crear',
  direccion: 'a_garmin',
  estado: 'pendiente',
  fecha: '2099-03-02',
  titulo: 'Series',
  resultado: null,
  creadaEn: '2099-03-01T10:00:00Z',
  confirmadaEn: null,
  actualizadaEn: '2099-03-01T10:00:00Z',
};
const pintar = () =>
  render(
    <Providers fuente={fuenteFalsa()}>
      <SincronizarPlanGarmin selecciones={[{ diferenciaId: 'd1', decision: 'conservar_plan' }]} onHecho={() => {}} />
    </Providers>,
  );

describe('SincronizarPlanGarmin', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(api.prepararSincronizacion).mockResolvedValue({
      operaciones: [operacion],
      escriturasGarmin: 1,
      bloqueos: [],
    });
    vi.mocked(api.confirmarSincronizacion).mockResolvedValue({
      operaciones: [{ ...operacion, estado: 'incierta', resultado: 'No se sabe.' }],
    });
  });

  it('volver sin escribir no confirma', async () => {
    pintar();
    await userEvent.click(screen.getByRole('button', { name: 'Revisar y confirmar' }));
    await userEvent.click(await screen.findByRole('button', { name: 'Volver sin escribir' }));
    expect(api.confirmarSincronizacion).not.toHaveBeenCalled();
  });

  it('confirma una vez, con las escrituras vistas, y enseña el resultado sin reenviar', async () => {
    pintar();
    await userEvent.click(screen.getByRole('button', { name: 'Revisar y confirmar' }));
    await userEvent.dblClick(await screen.findByRole('button', { name: 'Confirmar (1 escritura en Garmin)' }));
    expect(api.confirmarSincronizacion).toHaveBeenCalledTimes(1);
    expect(api.confirmarSincronizacion).toHaveBeenCalledWith(['o1'], 1);
    expect(await screen.findByText('No se sabe.')).toBeInTheDocument();
  });
});
