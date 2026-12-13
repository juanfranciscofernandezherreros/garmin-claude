// Spec 0100 (T036): cada estado ofrece solo lo seguro. Datos inventados.
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Providers } from '@/app/providers';
import * as api from '@/features/plan/api';
import { HistorialSincronizacion } from '@/features/plan/HistorialSincronizacion';
import { fuenteFalsa } from '@/test/render';

vi.mock('@/features/plan/api');

const operacion = (estado: api.Operacion['estado']): api.Operacion => ({
  id: estado,
  diferenciaId: null,
  accion: 'actualizar',
  direccion: 'a_garmin',
  estado,
  fecha: '2099-03-02',
  titulo: `Sesión ${estado}`,
  resultado: null,
  creadaEn: '2099-03-01T10:00:00Z',
  confirmadaEn: null,
  actualizadaEn: '2099-03-01T10:00:00Z',
});
const pintar = () =>
  render(
    <Providers fuente={fuenteFalsa()}>
      <HistorialSincronizacion />
    </Providers>,
  );

describe('HistorialSincronizacion', () => {
  beforeEach(() => vi.resetAllMocks());

  it('lo aplicado no ofrece nada y lo incierto no ofrece reintentar', async () => {
    vi.mocked(api.leerOperaciones).mockResolvedValue({
      operaciones: [operacion('aplicada'), operacion('incierta')],
    });
    pintar();
    expect(await screen.findByRole('button', { name: 'Comprobar en Garmin' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Reintentar' })).not.toBeInTheDocument();
  });

  it('reintentar solo devuelve a pendiente: no confirma', async () => {
    vi.mocked(api.leerOperaciones).mockResolvedValue({ operaciones: [operacion('rechazada')] });
    pintar();
    await userEvent.click(await screen.findByRole('button', { name: 'Reintentar' }));
    expect(api.reintentarOperacion).toHaveBeenCalledWith('rechazada');
    expect(api.confirmarSincronizacion).not.toHaveBeenCalled();
  });
});
