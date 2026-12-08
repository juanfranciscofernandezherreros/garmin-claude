import type { Esquemas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { fD, fMiles } from '@/utils/format';

export function PasosHoy({ p, alDia }: { p: Esquemas['PasosHoy']; alDia: boolean }) {
  return (
    <Card title={`Pasos y calorías · ${fD(p.fecha)}`} className="md:col-span-12">
      <div className="flex items-baseline justify-between gap-2">
        <b className="text-3xl">{fMiles(p.pasos)}</b>
        <span className="text-suave">pasos de {fMiles(p.objetivo)}</span>
      </div>
      <progress className="my-2 w-full" max={100} value={p.pct ?? 0} aria-label="Pasos frente al objetivo" />
      <div className="flex items-baseline justify-between gap-2">
        <b className="text-3xl">{fMiles(p.kcal)}</b>
        <span className="text-suave">{alDia ? p.textoKcal : 'kcal quemadas ese día'}</span>
      </div>
      <p className="text-suave mb-2">
        {fMiles(p.kcal_activas)} activas + {fMiles(p.kcal - p.kcal_activas)} en reposo
        {alDia && p.enCurso ? ` · ${p.enCurso}` : ''}
      </p>
      <Metrics>
        <Metric valor={fMiles(p.pasos7)} texto="pasos/día · 7 días" />
        <Metric valor={fMiles(p.kcal7)} texto="kcal/día · 7 días" />
        <Metric valor={`${p.diasObjetivo}/${p.dias}`} texto="días con objetivo (30 d)" />
      </Metrics>
    </Card>
  );
}
