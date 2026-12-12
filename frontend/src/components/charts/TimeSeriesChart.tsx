import { useCallback } from 'react';
import { ChartDataTable } from './ChartDataTable';
import { EChart } from './EChart';
import { iguales, useEstable } from './useEstable';
import { color } from './useVersionTema';

export type Serie = { nombre: string; color: string; y: (number | null)[]; formato: (v: number) => string };
type Props = {
  titulo: string;
  x: string[];
  series: Serie[];
  alto?: number;
  invertido?: boolean;
  zoom?: boolean;
  ejesPropios?: boolean;
};

const mismaSerie = (a: Serie, b: Serie) =>
  a.nombre === b.nombre && a.color === b.color && a.formato === b.formato && iguales(a.y, b.y);

const valor = (s: Serie, i: number) => {
  const v = s.y[i];
  return v == null ? 'sin datos' : s.formato(v);
};

/** Líneas sobre un eje común. Los huecos se ven como huecos. «invertido»: en ritmo, menos es mejor y va arriba. */
export function TimeSeriesChart({
  titulo,
  x: xNuevo,
  series: seriesNuevas,
  alto = 180,
  invertido,
  zoom,
  ejesPropios,
}: Props) {
  const x = useEstable(xNuevo, (a, b) => iguales(a, b));
  const series = useEstable(seriesNuevas, (a, b) => iguales(a, b, mismaSerie));
  const opciones = useCallback(
    () => ({
      grid: { left: 4, right: 8, top: series.length > 1 ? 28 : 10, bottom: zoom ? 44 : 4, containLabel: true },
      legend: series.length > 1 ? { top: 0, textStyle: { color: color('var(--mut)') } } : undefined,
      tooltip: {
        trigger: 'axis' as const,
        confine: true,
        formatter: (p: unknown) => {
          const i = (p as { dataIndex: number }[])[0]?.dataIndex ?? 0;
          return [x[i] ?? '', ...series.map((s) => `${s.nombre}: <b>${valor(s, i)}</b>`)].join('<br>');
        },
      },
      dataZoom: zoom ? [{ type: 'inside' as const }, { type: 'slider' as const, height: 18, bottom: 6 }] : undefined,
      xAxis: { type: 'category' as const, data: x, boundaryGap: false },
      yAxis: (ejesPropios ? series : series.slice(0, 1)).map((s, i) => ({
        type: 'value' as const,
        scale: true,
        inverse: invertido,
        axisLabel: { formatter: (v: number) => s.formato(v) },
        splitLine: { show: i === 0, lineStyle: { color: color('var(--bd)') } },
      })),
      series: series.map((s, i) => ({
        name: s.nombre,
        yAxisIndex: ejesPropios ? i : 0,
        type: 'line' as const,
        showSymbol: s.y.length < 40,
        connectNulls: false,
        itemStyle: { color: color(s.color) },
        data: s.y.map((v) => v ?? '-'),
      })),
    }),
    [x, series, invertido, zoom, ejesPropios],
  );
  return (
    <>
      <EChart opciones={opciones} alto={alto} etiqueta={titulo} />
      <ChartDataTable
        titulo={titulo}
        columnas={['Cuándo', ...series.map((s) => s.nombre)]}
        filas={x.map((etiqueta, i) => [etiqueta, ...series.map((s) => valor(s, i))])}
      />
    </>
  );
}
