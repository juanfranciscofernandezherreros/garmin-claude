// Recuperación, pasos y calorías de 30 días.
import { useState } from 'react';
import type { Vistas } from '@/api/types';
import { CategoryChart } from '@/components/charts/CategoryChart';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { Card, Grid } from '@/components/common/Card';
import { Table, Td, Th } from '@/components/common/Table';
import { Button } from '@/components/ui/button';
import { diaMes } from '@/utils/dates';
import { fD, fDia, fH, fMiles, fR } from '@/utils/format';

const horas = (v: number) => fH(v);
const pasos = (v: number) => `${fMiles(v)} pasos`;
const kcal = (v: number) => `${fMiles(v)} kcal`;

export function Sueno({ v }: { v: Vistas }) {
  const dias = v.forma.salud30;
  if (!dias.length) return null;
  const x = dias.map((d) => diaMes(d.fecha));
  return (
    <Grid>
      <Card title="Sueño · 30 días" className="md:col-span-6">
        <CategoryChart
          titulo="Horas de sueño"
          formato={horas}
          barras={dias.map((d, i) => ({
            etiqueta: x[i] ?? '',
            valor: d.sueno_h,
            color: `var(--${d.nivel})`,
            detalle: `${fDia(d.fecha)}${d.sueno_h == null ? '' : ` · puntuación ${fR(d.sueno_pts)}`}`,
          }))}
        />
        <p className="text-suave text-xs">Puntuación: verde ≥ 80 bueno · naranja 60–79 regular · rojo &lt; 60 flojo</p>
      </Card>
      <Card title="VFC nocturna y pulso en reposo · 30 días" className="md:col-span-6">
        <TimeSeriesChart
          titulo="VFC nocturna y pulso en reposo"
          x={x}
          series={[
            { nombre: 'VFC', color: '#0ea5e9', y: dias.map((d) => d.vfc), formato: (n) => `${Math.round(n)} ms` },
            {
              nombre: 'FC reposo',
              color: '#ef4444',
              y: dias.map((d) => d.fc_reposo),
              formato: (n) => `${Math.round(n)} ppm`,
            },
          ]}
        />
      </Card>
    </Grid>
  );
}

const MODOS = [
  ['tabla', 'Tabla'],
  ['pasos', 'Gráfica de pasos'],
  ['kcal', 'Gráfica de calorías'],
] as const;

export function PasosYCalorias({ v }: { v: Vistas }) {
  const [modo, setModo] = useState<(typeof MODOS)[number][0]>('tabla');
  const dias = v.forma.pasos30;
  if (!dias.length) return null;
  const iconos = (fecha: string) =>
    (v.hechas[fecha] ?? []).map((h) => (h.tipo ? (v.actividad.tipos[h.tipo]?.icono ?? '•') : '•')).join(' ');
  return (
    <Grid>
      <Card
        title="Pasos y calorías · 30 días"
        className="md:col-span-12"
        aside={
          <span className="flex flex-wrap gap-1">
            {MODOS.map(([m, nombre]) => (
              <Button
                key={m}
                variante={m === modo ? 'principal' : 'secundario'}
                aria-pressed={m === modo}
                onClick={() => setModo(m)}
              >
                {nombre}
              </Button>
            ))}
          </span>
        }
      >
        {modo === 'tabla' ? (
          <Table etiqueta="Pasos y calorías por día">
            <thead>
              <tr>
                {['Fecha', 'Pasos', 'Objetivo', '%', 'Kcal totales', 'Activas', 'Reposo', 'Actividad'].map((c) => (
                  <Th key={c}>{c}</Th>
                ))}
              </tr>
            </thead>
            <tbody>
              {[...dias].reverse().map((d) => (
                <tr key={d.fecha}>
                  <Td>{fDia(d.fecha)}</Td>
                  <Td>
                    <b>{fMiles(d.pasos)}</b>
                  </Td>
                  <Td>{fMiles(d.objetivo)}</Td>
                  <Td>{d.pct == null ? '–' : `${fR(d.pct)}%`}</Td>
                  <Td>
                    <b>{fMiles(d.kcal)}</b>
                  </Td>
                  <Td>{fMiles(d.kcal_activas)}</Td>
                  <Td>{d.kcal != null && d.kcal_activas != null ? fMiles(d.kcal - d.kcal_activas) : '–'}</Td>
                  <Td>{iconos(d.fecha)}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        ) : (
          <CategoryChart
            titulo={modo === 'pasos' ? 'Pasos por día' : 'Calorías por día'}
            formato={modo === 'pasos' ? pasos : kcal}
            barras={dias.map((d) => ({
              etiqueta: diaMes(d.fecha),
              valor: (modo === 'pasos' ? d.pasos : d.kcal) ?? null,
              color: modo === 'kcal' ? '#f97316' : (d.pasos ?? 0) >= (d.objetivo ?? 0) ? 'var(--ok)' : 'var(--neutral)',
              detalle: fD(d.fecha),
            }))}
          />
        )}
      </Card>
    </Grid>
  );
}
