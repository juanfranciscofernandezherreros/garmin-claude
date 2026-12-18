// Ficha de una actividad. Qué se enseña y las cifras derivadas vienen de las vistas del backend.
import type { Esquemas, ConActividad } from '@/api/types';
import { TimeSeriesChart } from '@/components/charts/TimeSeriesChart';
import { Card } from '@/components/common/Card';
import { Drawer } from '@/components/common/Drawer';
import { Metric, Metrics } from '@/components/common/MetricCard';
import { Table, Td, Th } from '@/components/common/Table';
import { fD, fMinutos, fN, fP, fR, fT } from '@/utils/format';
import { useDetalleActividad } from '@/data/queries';
import { nombreTipo } from './hooks/filtros';

type Ficha = Esquemas['FichaActividad'];
const COLOR_ZONA = ['#94a3b8', '#3b82f6', '#22c55e', '#f59e0b', '#ef4444'];

function kpi({ clave, v, v2 }: Esquemas['Kpi']): [string, string] | null {
  if (v == null) return null;
  const r = (x: number | null | undefined) => (x == null ? '–' : String(Math.round(x)));
  const tabla: Record<string, [string, string]> = {
    dist: [`${fN(v / 1000, 2)} km`, 'Distancia'],
    tiempo: [fT(v), 'Tiempo'],
    ritmo: [`${fP(v)} /km`, 'Ritmo medio'],
    fc: [`${r(v)} / ${r(v2)}`, 'FC media / máx'],
    kcal: [r(v), 'Kcal'],
    desnivel: [`${r(v)} m`, 'Desnivel +'],
    efecto: [fN(v), 'Efecto aeróbico'],
    carga: [r(v), 'Carga'],
    vo2: [fR(v), 'VO2 max'],
    zancada: [`${fN(v / 100, 2)} m`, 'Longitud de zancada'],
    contacto: [`${r(v)} ms`, 'Contacto con el suelo'],
    oscilacion: [`${fN(v)} cm`, 'Oscilación vertical'],
    relacion: [`${fN(v)} %`, 'Relación vertical'],
  };
  return tabla[clave] ?? null;
}

function Zonas({ f }: { f: Ficha }) {
  if (!f.zonas.length) return null;
  return (
    <Card title="Zonas de frecuencia cardíaca" className="mt-3">
      <div className="flex h-3 overflow-hidden rounded" aria-hidden="true">
        {f.zonas.map(([z], i) => (
          <i key={z} style={{ width: `${f.zonasPct[i] ?? 0}%`, background: COLOR_ZONA[z - 1] }} />
        ))}
      </div>
      <ul className="mt-2 flex flex-wrap gap-x-3 text-xs">
        {f.zonas.map(([z, segundos], i) => (
          <li key={z}>
            <span style={{ color: COLOR_ZONA[z - 1] }} aria-hidden="true">
              ●
            </span>{' '}
            Z{z} · {fT(segundos)} ({f.zonasPct[i] ?? 0}%)
          </li>
        ))}
      </ul>
    </Card>
  );
}

const entero = (unidad: string) => (n: number) => `${Math.round(n)} ${unidad}`;
const SERIES = [
  {
    clave: 'hr',
    titulo: 'Frecuencia cardíaca',
    nombre: 'FC',
    color: '#ef4444',
    formato: entero('bpm'),
    carrera: false,
  },
  {
    clave: 'sp',
    titulo: 'Ritmo (min/km)',
    nombre: 'Ritmo',
    color: '#f97316',
    formato: (n: number) => fMinutos(n),
    carrera: true,
  },
  { clave: 'el', titulo: 'Altitud (m)', nombre: 'Altitud', color: '#16a34a', formato: entero('m'), carrera: false },
  { clave: 'cad', titulo: 'Cadencia', nombre: 'Cadencia', color: '#8b5cf6', formato: entero('ppm'), carrera: true },
  { clave: 'pw', titulo: 'Potencia (W)', nombre: 'Potencia', color: '#0891b2', formato: entero('W'), carrera: true },
] as const;

function Evolucion({ f, carrera }: { f: Ficha; carrera: boolean }) {
  const s = f.s;
  if (!s?.t) return null;
  const x = s.t.map((t) => fT(t));
  const visibles = SERIES.filter((g) => s[g.clave]?.some((n) => n != null) && (carrera || !g.carrera));
  if (!visibles.length) return null;
  return (
    <Card title="Evolución" className="mt-3">
      {visibles.map((g) => (
        <div key={g.clave}>
          <p className="text-suave mt-1.5 text-xs">{g.titulo}</p>
          <TimeSeriesChart
            titulo={g.titulo}
            alto={140}
            zoom
            x={x}
            series={[{ nombre: g.nombre, color: g.color, y: s[g.clave] ?? [], formato: g.formato }]}
          />
        </div>
      ))}
    </Card>
  );
}

function Vueltas({ f }: { f: Ficha }) {
  if (f.vueltas.length < 2) return null;
  const o = (n: number | null) => (n == null ? '–' : fR(n));
  return (
    <Card title="Vueltas" className="mt-3">
      <Table etiqueta="Vueltas de la actividad">
        <thead>
          <tr>
            {['#', 'Km', 'Tiempo', 'Ritmo', 'FC', 'Máx', 'Desn+', 'Cad', 'W'].map((c) => (
              <Th key={c}>{c}</Th>
            ))}
          </tr>
        </thead>
        <tbody>
          {f.vueltas.map(([metros, segundos, fc, max, velocidad, desnivel, cadencia, potencia], i) => (
            <tr key={i}>
              <Td>{i + 1}</Td>
              <Td>{metros == null ? '–' : fN(metros / 1000, 2)}</Td>
              <Td>{fT(segundos)}</Td>
              <Td>{fP(velocidad)}</Td>
              <Td>{o(fc)}</Td>
              <Td>{o(max)}</Td>
              <Td>{o(desnivel)}</Td>
              <Td>{o(cadencia)}</Td>
              <Td>{o(potencia)}</Td>
            </tr>
          ))}
        </tbody>
      </Table>
    </Card>
  );
}

function Series({ f }: { f: Ficha }) {
  if (!f.series.length) return null;
  return (
    <Card title="Series" className="mt-3">
      <Table etiqueta="Series de fuerza">
        <thead>
          <tr>
            {['#', 'Ejercicio', 'Reps', 'Peso', 'Tiempo'].map((c) => (
              <Th key={c}>{c}</Th>
            ))}
          </tr>
        </thead>
        <tbody>
          {f.series.map(([ejercicio, reps, gramos, segundos], i) => (
            <tr key={i}>
              <Td>{i + 1}</Td>
              <Td>{(ejercicio ?? '–').replaceAll('_', ' ').toLowerCase()}</Td>
              <Td>{reps ?? '–'}</Td>
              <Td>{gramos == null ? '–' : `${fR(Math.round(gramos / 10) / 100)} kg`}</Td>
              <Td>{fT(segundos)}</Td>
            </tr>
          ))}
        </tbody>
      </Table>
    </Card>
  );
}

export function ActivityDetail({ v, id, onClose }: { v: ConActividad; id: number; onClose(): void }) {
  const a = v.actividad.lista.find((x) => x.id === id);
  // La ficha se pide al abrirla: /vistas ya no lleva la de todas las actividades (spec 0096, P33)
  const ficha = useDetalleActividad(id);
  const f = ficha.data?.detalle;
  if (a && !f && !ficha.error) {
    return (
      <Drawer titulo="Actividad" onClose={onClose}>
        <p className="text-suave" role="status">
          Cargando la actividad…
        </p>
      </Drawer>
    );
  }
  if (!a || !f) {
    return (
      <Drawer titulo="Actividad" onClose={onClose}>
        <p className="text-suave">No está en los datos guardados.</p>
      </Drawer>
    );
  }
  const t = nombreTipo(v, a.tipo);
  const clima = f.wx ? ` · ${fR(f.wx[0])}°C, ${fR(f.wx[1])}% hum., viento ${fR(f.wx[2])}` : '';
  return (
    <Drawer titulo={`${t.icono} ${a.nombre || t.nombre}`} onClose={onClose}>
      <p className="text-suave mb-3">
        {fD(a.inicio)} · {a.inicio.slice(11, 16)} · {t.nombre}
        {a.lugar && ` · ${a.lugar}`}
        {clima}
      </p>
      <Metrics>
        {f.kpis.map((k) => {
          const par = kpi(k);
          return par && <Metric key={k.clave} valor={par[0]} texto={par[1]} />;
        })}
      </Metrics>
      <Zonas f={f} />
      <Evolucion f={f} carrera={a.carrera} />
      {a.distancia > 0 && <Vueltas f={f} />}
      <Series f={f} />
    </Drawer>
  );
}
