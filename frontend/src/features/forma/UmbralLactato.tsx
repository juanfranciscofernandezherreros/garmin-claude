import type { Esquemas } from '@/api/types';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { Card, Grid } from '@/components/common/Card';
import { fD, fMinutos, fN, fP, fR } from '@/utils/format';

type Kpi = Esquemas['KpiUmbral'];

const FORMATO: Record<number, (v: number) => string> = {
  1: (v) => `${fMinutos(v)} /km`,
  2: (v) => `${Math.round(v)} ppm`,
  3: (v) => `${Math.round(v)} W`,
};
const UNIDAD: Record<number, string> = { 1: ' s/km', 2: ' ppm', 3: ' W' };

function Cambio({ kpi, cambio }: { kpi: Kpi; cambio: Esquemas['Cambio'] | null }) {
  if (!cambio) return null;
  const desde = `desde el ${fD(cambio.fecha)}`;
  if (!cambio.v) return <p className="text-suave">= {desde}</p>;
  const bueno = kpi.mejor === 'menos' ? cambio.v < 0 : kpi.mejor === 'mas' ? cambio.v > 0 : null;
  const tono = bueno == null ? 'text-suave' : bueno ? 'text-ok' : 'text-bad';
  return (
    <p>
      <b className={tono}>
        {cambio.v > 0 ? '+' : '−'}
        {fR(Math.abs(cambio.v))}
        {UNIDAD[kpi.i]}
      </b>{' '}
      <span className="text-suave">{desde}</span>
    </p>
  );
}

const actual = (k: Kpi) =>
  k.i === 1 ? `${fP(k.ultimo.velocidad)} /km` : k.i === 2 ? `${fR(k.ultimo.fc)} ppm` : `${fR(k.ultimo.potencia)} W`;

export function UmbralLactato({ u }: { u: Esquemas['UmbralVista'] }) {
  return (
    <Grid>
      <Card title="Umbral de lactato" className="md:col-span-12">
        <p className="text-suave">
          Estimación de Garmin · última actualización {fD(u.fecha)} · {u.mediciones} mediciones. Ritmo, pulso y potencia
          que puedes mantener ~1 h. Garmin lo recalcula tras carreras exigentes; si el ritmo baja con la misma FC, estás
          mejorando.
        </p>
      </Card>
      {u.kpis.map((k) => (
        <Card key={k.clave} title={`${k.nombre} en umbral`} className="md:col-span-4">
          <p className="text-3xl font-bold">{actual(k)}</p>
          {k.i === 3 && u.peso && k.ultimo.potencia != null && (
            <p className="text-suave">
              {fN(k.ultimo.potencia / u.peso, 2)} W/kg con {fR(u.peso)} kg
            </p>
          )}
          <Cambio kpi={k} cambio={k.anterior} />
          <Cambio kpi={k} cambio={k.inicio} />
          <TimeSeriesChart
            titulo={`${k.nombre} en umbral`}
            alto={140}
            invertido={k.i === 1}
            x={k.serie.map((p) => fD(p.fecha))}
            series={[{ nombre: k.nombre, color: k.color, y: k.serie.map((p) => p.y), formato: FORMATO[k.i] ?? fR }]}
          />
        </Card>
      ))}
    </Grid>
  );
}
