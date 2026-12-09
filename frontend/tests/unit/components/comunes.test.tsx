import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '@/api/errors';
import { ChartDataTable } from '@/components/charts/ChartDataTable';
import { ConfirmDialog } from '@/components/common/ConfirmDialog';
import { Metric } from '@/components/common/MetricCard';
import { EmptyState, ErrorState, LoadingSkeleton } from '@/components/common/States';

describe('componentes comunes', () => {
  it('la carga se anuncia y lo vacío se explica', () => {
    render(
      <>
        <LoadingSkeleton />
        <EmptyState>Nada todavía</EmptyState>
        <Metric valor="9,5 km" texto="Distancia" />
      </>,
    );
    expect(screen.getByRole('status')).toHaveTextContent('Cargando…');
    expect(screen.getByText('Nada todavía')).toBeVisible();
    expect(screen.getByText('9,5 km')).toBeVisible();
  });

  it('el error se puede reintentar salvo que requiera conexión', async () => {
    const reintentar = vi.fn();
    const { rerender } = render(<ErrorState error={new ApiError('servidor', 'Fallo.')} onRetry={reintentar} />);
    await userEvent.click(screen.getByRole('button', { name: 'Reintentar' }));
    expect(reintentar).toHaveBeenCalled();
    rerender(<ErrorState error={new ApiError('sin_conexion_snapshot', 'Requiere conexión')} onRetry={reintentar} />);
    expect(screen.queryByRole('button')).toBeNull();
  });

  it('la confirmación se cancela con Escape y no confirma sola', async () => {
    const confirmar = vi.fn();
    const cancelar = vi.fn();
    render(
      <ConfirmDialog abierto titulo="¿Seguro?" descripcion="Se borra." onConfirm={confirmar} onCancel={cancelar} />,
    );
    expect(screen.getByRole('dialog', { name: '¿Seguro?' })).toBeVisible();
    await userEvent.keyboard('{Escape}');
    expect(cancelar).toHaveBeenCalled();
    expect(confirmar).not.toHaveBeenCalled();
  });

  it('cada gráfica tiene su tabla con los mismos datos', () => {
    render(<ChartDataTable titulo="Volumen" columnas={['Semana', 'km']} filas={[['07/12', '18,0']]} />);
    expect(screen.getByRole('table', { hidden: true })).toHaveTextContent('18,0');
  });
});
