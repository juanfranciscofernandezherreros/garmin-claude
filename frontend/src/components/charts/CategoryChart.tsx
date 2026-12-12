import { useCallback } from 'react';
import { ChartDataTable } from './ChartDataTable';
import { EChart } from './EChart';
import { iguales, useEstable } from './useEstable';
import { color } from './useVersionTema';

export type Barra = { etiqueta: string; valor: number | null; color?: string; detalle?: string };
type Props = { titulo: string; barras: Barra[]; formato: (v: number) => string; alto?: number };

/** Barras por categoría. Un valor ausente queda en blanco, no en cero. */
export function CategoryChart({ titulo, barras: barrasNuevas, formato, alto = 180 }: Props) {
  const barras = useEstable(barrasNuevas, (a, b) =>
    iguales(
      a,
      b,
      (p, q) => p.etiqueta === q.etiqueta && p.valor === q.valor && p.color === q.color && p.detalle === q.detalle,
    ),
  );
  const texto = (b: Barra) => (b.valor == null ? 'sin datos' : formato(b.valor));
  const opciones = useCallback(
    () => ({
      grid: { left: 4, right: 4, top: 10, bottom: 4, containLabel: true },
      tooltip: {
        trigger: 'axis' as const,
        confine: true,
        formatter: (p: unknown) => {
          const b = barras[(p as { dataIndex: number }[])[0]?.dataIndex ?? 0];
          if (!b) return '';
          return `${b.detalle ?? b.etiqueta}<br><b>${b.valor == null ? 'sin datos' : formato(b.valor)}</b>`;
        },
      },
      xAxis: { type: 'category' as const, data: barras.map((b) => b.etiqueta) },
      yAxis: { type: 'value' as const, splitLine: { lineStyle: { color: color('var(--bd)') } } },
      series: [
        {
          type: 'bar' as const,
          data: barras.map((b) => ({ value: b.valor ?? '-', itemStyle: { color: color(b.color ?? 'var(--ac)') } })),
        },
      ],
    }),
    [barras, formato],
  );
  return (
    <>
      <EChart opciones={opciones} alto={alto} etiqueta={titulo} />
      <ChartDataTable
        titulo={titulo}
        columnas={['Cuándo', 'Valor']}
        filas={barras.map((b) => [b.detalle ?? b.etiqueta, texto(b)])}
      />
    </>
  );
}
