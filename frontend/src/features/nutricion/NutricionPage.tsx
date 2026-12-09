// Los objetivos, calorías y escenarios llegan calculados: aquí no se recomputa nada.
import type { Vistas } from '@/api/types';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { Card, Grid } from '@/components/common/Card';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { ConVistas } from '@/components/common/QueryView';
import { EmptyState } from '@/components/common/States';
import { Table, Td, Th } from '@/components/common/Table';
import { diaMes } from '@/utils/dates';
import { fN } from '@/utils/format';
import { CalendarioDietas } from './CalendarioDietas';
import { MealCalendar } from './MealCalendar';

const kg = (n: number) => `${fN(n)} kg`;

function Filas({ titulo, items, className }: { titulo: string; items: [string, string][]; className: string }) {
  return (
    <Card title={titulo} className={className}>
      <dl>
        {items.map(([nombre, texto]) => (
          <div key={nombre} className="border-borde flex flex-col gap-x-3 py-2 not-first:border-t sm:flex-row">
            <dt className="min-w-36 font-semibold">{nombre}</dt>
            <dd className="m-0">{texto}</dd>
          </div>
        ))}
      </dl>
    </Card>
  );
}

function Nutricion({ v }: { v: Vistas }) {
  const n = v.nutricion;
  const meta = Number(n.meta.replace(',', '.'));
  return (
    <Grid>
      <Card title="Mi agenda de comidas" className="border-l-acento border-l-4 md:col-span-12">
        <MealCalendar v={v} />
      </Card>
      <Card title="Gasto y pérdida prevista" className="border-l-ok border-l-4 md:col-span-12">
        <Metrics>
          {n.gasto.map(([valor, texto]) => (
            <Metric key={texto} valor={valor} texto={texto} />
          ))}
        </Metrics>
        <Table etiqueta="Escenarios de pérdida de peso" className="mt-2">
          <thead>
            <tr>
              {['Escenario', 'Gasto diario', 'Perdido a 31/01', 'Peso a 31/01', `Llegas a ${n.meta} kg`].map((c) => (
                <Th key={c}>{c}</Th>
              ))}
            </tr>
          </thead>
          <tbody>
            {n.escenarios.map((e) => (
              <tr key={e[0]}>
                {e.map((celda, i) => (
                  <Td key={i}>{celda}</Td>
                ))}
              </tr>
            ))}
          </tbody>
        </Table>
        <p className="text-suave mt-2">{n.notaGasto}</p>
      </Card>
      {n.kpis.map(([valor, texto, nota]) => (
        <Card key={texto} className="md:col-span-3">
          <Metric valor={valor} texto={texto} nota={nota} />
        </Card>
      ))}
      <Card title="Calendario de comidas" className="md:col-span-12">
        <CalendarioDietas v={v} />
      </Card>
      <Card title="Calorías por tipo de día" className="md:col-span-6">
        <Table etiqueta="Calorías por tipo de día">
          <thead>
            <tr>
              {['Tipo', 'Cuándo', 'Con déficit', 'Sin déficit', 'Carbohidratos'].map((c) => (
                <Th key={c}>{c}</Th>
              ))}
            </tr>
          </thead>
          <tbody>
            {n.tipos.map((t) => (
              <tr key={t.nombre}>
                <Td>
                  <span style={{ color: t.col }} aria-hidden="true">
                    ●
                  </span>{' '}
                  {t.nombre}
                </Td>
                <Td className="min-w-40 whitespace-normal">{t.cuando}</Td>
                <Td>{t.con}</Td>
                <Td>{t.sin}</Td>
                <Td>{t.hc}</Td>
              </tr>
            ))}
          </tbody>
        </Table>
        <p className="text-suave mt-2">{n.notaTipos}</p>
      </Card>
      <Card title="Peso" className="md:col-span-6">
        {n.peso.length >= 2 ? (
          <TimeSeriesChart
            titulo="Peso y objetivo"
            x={n.peso.map((p) => diaMes(p.fecha))}
            series={[
              { nombre: 'Peso', color: '#0ea5e9', y: n.peso.map((p) => p.kg), formato: kg },
              ...(Number.isFinite(meta)
                ? [{ nombre: 'Objetivo', color: '#22c55e', y: n.peso.map(() => meta), formato: kg }]
                : []),
            ]}
          />
        ) : (
          <EmptyState>{n.sinPeso}</EmptyState>
        )}
      </Card>
      {n.menus.map((m) => (
        <Filas key={m.titulo} titulo={m.titulo} items={m.items} className="md:col-span-6" />
      ))}
      <Filas titulo="Reglas" items={n.reglas} className="md:col-span-12" />
    </Grid>
  );
}

export function NutricionPage() {
  return <ConVistas>{(v) => <Nutricion v={v} />}</ConVistas>;
}
