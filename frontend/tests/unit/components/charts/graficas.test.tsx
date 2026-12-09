// Las gráficas reciben las series hechas, se redimensionan, cambian con el tema y se liberan al desmontar.
import { act, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { CategoryChart } from '@/components/charts/CategoryChart';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';

const grafica = vi.hoisted(() => ({ setOption: vi.fn(), resize: vi.fn(), dispose: vi.fn() }));
vi.mock('@/components/charts/echarts', () => ({ echarts: { init: () => grafica } }));
let alRedimensionar: () => void = () => undefined;

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockReturnValue(320);
  vi.stubGlobal(
    'ResizeObserver',
    class {
      constructor(f: () => void) {
        alRedimensionar = f;
      }
      observe() {}
      disconnect() {}
    },
  );
});

const serie = { nombre: 'FC', color: '#000', y: [0, null, 150], formato: (v: number) => `${v} ppm` };

describe('gráficas', () => {
  it('una serie con huecos: el hueco no es un cero, ni en la gráfica ni en la tabla', async () => {
    render(<TimeSeriesChart titulo="Pulso" x={['a', 'b', 'c']} series={[serie]} />);
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalled());
    const opciones = grafica.setOption.mock.calls[0]?.[0] as { series: { data: unknown[] }[] };
    expect(opciones.series[0]?.data).toEqual([0, '-', 150]);
    expect(screen.getByRole('table').textContent).toContain('0 ppm');
    expect(screen.getByRole('table').textContent).toContain('sin datos');
    expect(screen.getByRole('img', { name: 'Pulso' })).toBeInTheDocument();
  });

  it('se redimensiona, se repinta al cambiar el tema y se libera al desmontar', async () => {
    const { unmount } = render(
      <CategoryChart titulo="Km" barras={[{ etiqueta: 'L', valor: null }]} formato={String} />,
    );
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(1));
    act(() => alRedimensionar());
    expect(grafica.resize).toHaveBeenCalled();
    await act(async () => {
      document.documentElement.setAttribute('data-theme', 'dark');
      await Promise.resolve();
    });
    expect(grafica.dispose).toHaveBeenCalledTimes(1);
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(2));
    unmount();
    expect(grafica.dispose).toHaveBeenCalledTimes(2);
    document.documentElement.removeAttribute('data-theme');
  });
});
