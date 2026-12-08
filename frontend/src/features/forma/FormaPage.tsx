import type { Vistas } from '@/api/types';
import { TimeSeriesChart, type Serie } from '@/components/charts/TimeSeriesChart';
import { Card, Grid } from '@/components/common/Card';
import { ConVistas } from '@/components/common/QueryView';
import { fD, fMinutos, fN } from '@/utils/format';
import { PasosYCalorias, Sueno } from './Diario';
import { Marcas } from './Marcas';
import { TarjetasGarmin } from './TarjetasGarmin';
import { UmbralLactato } from './UmbralLactato';
import { Prediccion, Vo2 } from './Vo2yPrediccion';

const ritmo = (n: number) => fMinutos(n);
const pulso = (n: number) => `${Math.round(n)} ppm`;
const metros = (n: number) => `${fN(n, 2)} m`;

function Carreras({ s }: { s: Vistas['forma']['series'] }) {
  const x = s.inicio.map((i) => fD(i));
  const graficas: { titulo: string; series: Serie[]; invertido?: boolean; nota?: string }[] = [
    {
      titulo: 'Ritmo en carrera · media móvil 5',
      invertido: true,
      series: [
        { nombre: 'Ritmo', color: '#fdba74', y: s.ritmo, formato: ritmo },
        { nombre: 'Media móvil', color: '#f97316', y: s.ritmoMedia, formato: ritmo },
      ],
    },
    { titulo: 'FC media en carrera', series: [{ nombre: 'FC media', color: '#ef4444', y: s.fc, formato: pulso }] },
    {
      titulo: 'Eficiencia · metros por latido',
      nota: 'Más metros por latido = vas más rápido con el mismo pulso.',
      series: [
        { nombre: 'Metros/latido', color: '#86efac', y: s.ef, formato: metros },
        { nombre: 'Media móvil', color: '#16a34a', y: s.efMedia, formato: metros },
      ],
    },
  ];
  return (
    <>
      {graficas.map((g) => (
        <Card key={g.titulo} title={g.titulo} className="md:col-span-4">
          <TimeSeriesChart titulo={g.titulo} x={x} series={g.series} invertido={g.invertido} />
          {g.nota && <p className="text-suave text-xs">{g.nota}</p>}
        </Card>
      ))}
    </>
  );
}

function Forma({ v }: { v: Vistas }) {
  const f = v.forma;
  return (
    <>
      <TarjetasGarmin forma={f} />
      {f.umbral && <UmbralLactato u={f.umbral} />}
      <Grid>
        {f.vo2 && <Vo2 v={f.vo2} />}
        {f.pred && <Prediccion p={f.pred} />}
        <Carreras s={f.series} />
        <Marcas marcas={f.marcas} records={f.records} />
      </Grid>
      <h2 className="mt-5 text-base font-semibold">Recuperación y actividad diaria · 30 días</h2>
      <Sueno v={v} />
      <PasosYCalorias v={v} />
    </>
  );
}

export function FormaPage() {
  return <ConVistas>{(v) => <Forma v={v} />}</ConVistas>;
}
