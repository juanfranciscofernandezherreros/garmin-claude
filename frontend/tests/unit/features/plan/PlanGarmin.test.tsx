// Spec 0100 (T016): descargar es una sola llamada de lectura y PLAN dice de cuándo son los datos. Datos inventados.
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Providers } from '@/app/providers';
import type { Vistas } from '@/api/types';
import * as api from '@/features/plan/api';
import { PlanGarmin } from '@/features/plan/PlanGarmin';
import { fuenteFalsa } from '@/test/render';

vi.mock('@/features/plan/api');

const vistas = { planPestana: {} } as unknown as Vistas;
const descarga = {
  desde: '2099-03-01',
  hasta: '2099-03-28',
  consultadaEn: '2099-03-01T10:00:00Z',
  sesiones: 0,
  incompletas: 0,
  actualizada: false,
  ultimoIntento: '2099-03-02T10:00:00Z',
};
const pintar = () =>
  render(
    <Providers fuente={fuenteFalsa()}>
      <PlanGarmin v={vistas} />
    </Providers>,
  );

describe('PlanGarmin', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(api.leerEstado).mockResolvedValue({
      descarga,
      comparacion: null,
      pendientes: 1,
      conflictos: 2,
      inciertas: 3,
    });
    vi.mocked(api.leerDiferencias).mockResolvedValue({
      desde: null,
      hasta: null,
      comparadaEn: null,
      actualizada: true,
      diferencias: [],
    });
    vi.mocked(api.leerOperaciones).mockResolvedValue({ operaciones: [] });
    vi.mocked(api.descargarPlan).mockResolvedValue({ descarga, sesiones: [], descartadas: 0 });
  });

  it('enseña los recuentos y avisa de que la copia no está al día', async () => {
    pintar();
    expect(await screen.findByText('Conflictos: 2')).toBeInTheDocument();
    expect(screen.getByText('Resultados inciertos: 3')).toBeInTheDocument();
    expect(screen.getByText(/no está actualizado/)).toBeInTheDocument();
  });

  it('descargar no confirma ni escribe nada', async () => {
    pintar();
    await userEvent.click(screen.getByRole('button', { name: 'Descargar plan desde Garmin' }));
    expect(api.descargarPlan).toHaveBeenCalledTimes(1);
    expect(api.confirmarSincronizacion).not.toHaveBeenCalled();
  });
});
