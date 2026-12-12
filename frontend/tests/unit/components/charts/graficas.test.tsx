// Las gráficas reciben las series hechas, se redimensionan, cambian con el tema y se liberan al desmontar.
import { act, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { CategoryChart } from '@/components/charts/CategoryChart';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';

const grafica = vi.hoisted(() => ({ setOption: vi.fn(), resize: vi.fn(), dispose: vi.fn() }));
const cuenta = vi.hoisted(() => ({ init: 0 }));
vi.mock('@/components/charts/echarts', () => ({
  echarts: {
    init: () => {
      cuenta.init++;
      return grafica;
    },
  },
}));
let alRedimensionar: () => void = () => undefined;

beforeEach(() => {
  vi.clearAllMocks();
  cuenta.init = 0;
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
    expect(grafica.dispose).not.toHaveBeenCalled(); // la misma gráfica se repinta con los colores nuevos
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(2));
    expect(cuenta.init).toBe(1);
    unmount();
    expect(grafica.dispose).toHaveBeenCalledTimes(1);
    document.documentElement.removeAttribute('data-theme');
  });
});

// Spec 0096, P22/P23: volver a pintar la página con los mismos datos no rehace las gráficas
describe('gráficas: repintados sin cambios', () => {
  const datos = () => ({
    x: ['a', 'b', 'c'],
    series: [{ nombre: 'FC', color: '#000', y: [1, 2, 3], formato: fmt }],
  });
  function fmt(v: number) {
    return `${v}`;
  }

  it('con series nuevas pero iguales, la gráfica no se crea ni se destruye otra vez', async () => {
    const d1 = datos();
    const { rerender } = render(<TimeSeriesChart titulo="FC" x={d1.x} series={d1.series} />);
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(1));
    for (let i = 0; i < 5; i++) {
      const d = datos(); // otra copia, como en cada renderizado de la página
      rerender(<TimeSeriesChart titulo="FC" x={d.x} series={d.series} />);
    }
    await act(async () => Promise.resolve());
    expect(cuenta.init).toBe(1);
    expect(grafica.dispose).not.toHaveBeenCalled();
    expect(grafica.setOption).toHaveBeenCalledTimes(1);
  });

  it('con datos distintos se repinta la misma gráfica, sin crear otra', async () => {
    const d1 = datos();
    const { rerender } = render(<TimeSeriesChart titulo="FC" x={d1.x} series={d1.series} />);
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(1));
    const d2 = datos();
    rerender(<TimeSeriesChart titulo="FC" x={d2.x} series={[{ ...serie, y: [3, 2, 1] }]} />);
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(2));
    const ultimas = grafica.setOption.mock.calls[1] as [{ series: { data: unknown[] }[] }, unknown];
    expect(ultimas[0].series[0]?.data).toEqual([3, 2, 1]);
    expect(ultimas[1]).toEqual({ notMerge: true }); // sin restos de la versión anterior
    expect(cuenta.init).toBe(1);
  });

  it('las barras iguales tampoco rehacen la gráfica', async () => {
    const barras = () => [
      { etiqueta: 'L', valor: 1 },
      { etiqueta: 'M', valor: null },
    ];
    const { rerender } = render(<CategoryChart titulo="Km" barras={barras()} formato={fmt} />);
    await waitFor(() => expect(grafica.setOption).toHaveBeenCalledTimes(1));
    rerender(<CategoryChart titulo="Km" barras={barras()} formato={fmt} />);
    await act(async () => Promise.resolve());
    expect(cuenta.init).toBe(1);
    expect(grafica.setOption).toHaveBeenCalledTimes(1);
  });
});
