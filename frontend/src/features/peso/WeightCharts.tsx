import type { Esquemas } from '@/api/types';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { Card } from '@/components/common/Card';
import { EmptyState } from '@/components/common/States';
import { diaMes } from '@/utils/dates';
import { fN } from '@/utils/format';

type Punto = Esquemas['PuntoY'];
type Linea = { nombre: string; color: string; puntos: Punto[]; unidad: string };

function Doble({ titulo, a, b }: { titulo: string; a: Linea; b: Linea }) {
  const mapa = new Map(b.puntos.map((p) => [p.fecha, p.y]));
  const serie = (l: Linea, y: (number | null)[]) => ({
    nombre: l.nombre,
    color: l.color,
    y,
    formato: (n: number) => `${fN(n)} ${l.unidad}`,
  });
  return (
    <Card title={titulo} className="md:col-span-6">
      {a.puntos.length < 2 ? (
        <EmptyState>Con dos mediciones aparece la gráfica.</EmptyState>
      ) : (
        <>
          <TimeSeriesChart
            titulo={titulo}
            ejesPropios
            x={a.puntos.map((p) => diaMes(p.fecha))}
            series={[
              serie(
                a,
                a.puntos.map((p) => p.y),
              ),
              serie(
                b,
                a.puntos.map((p) => mapa.get(p.fecha) ?? null),
              ),
            ]}
          />
          <p className="text-suave text-xs">Cada línea con su escala.</p>
        </>
      )}
    </Card>
  );
}

export function WeightCharts({ series }: { series: Esquemas['SeriesPeso'] }) {
  return (
    <>
      <Doble
        titulo="Evolución del peso"
        a={{ nombre: 'Peso', color: '#0ea5e9', puntos: series.peso, unidad: 'kg' }}
        b={{ nombre: 'Músculo', color: '#8b5cf6', puntos: series.musculo, unidad: 'kg' }}
      />
      <Doble
        titulo="Grasa y agua"
        a={{ nombre: 'Grasa', color: '#f97316', puntos: series.grasa, unidad: '%' }}
        b={{ nombre: 'Agua', color: '#14b8a6', puntos: series.agua, unidad: '%' }}
      />
    </>
  );
}
