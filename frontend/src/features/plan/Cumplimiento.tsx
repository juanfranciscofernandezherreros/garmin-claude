import type { Esquemas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Table, Td, Th } from '@/components/common/Table';
import { EmptyState } from '@/components/common/States';
import { fDia, fN, fR, fT } from '@/utils/format';

type F = Esquemas['Cumplimiento'];

const Si = () => (
  <span className="text-ok font-semibold">
    ✓<span className="sr-only">sí</span>
  </span>
);
const No = () => (
  <span className="text-bad font-semibold">
    ✗<span className="sr-only">no</span>
  </span>
);

function Larga({ l }: { l: F['l'] }) {
  if (!l) return <>–</>;
  if (l.estado === 'ko') return <No />;
  const km = `${fN(l.mx)}/${fR(l.km)} km`;
  return l.estado === 'ok' ? (
    <>
      <Si /> <span className="text-suave">{km}</span>
    </>
  ) : (
    <span className="text-warn">{km}</span>
  );
}

function Carrera({ rc }: { rc: F['rc'] }) {
  if (!rc) return <>–</>;
  if (!rc.ok) return <No />;
  return (
    <>
      <Si /> <span className="text-suave">{fT(rc.dur)}</span>
    </>
  );
}

export function Cumplimiento({ filas }: { filas: F[] }) {
  return (
    <Card title="Cumplimiento del plan" className="md:col-span-12">
      {filas.length ? (
        <>
          <Table etiqueta="Cumplimiento del plan por semana">
            <thead>
              <tr>
                {[
                  'Semana',
                  'Fase',
                  'Km de carrera (hecho / previsto)',
                  'Sesión clave',
                  'Larga',
                  'Carrera',
                  'Días con entreno',
                  'Sesiones hechas',
                ].map((c) => (
                  <Th key={c}>{c}</Th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filas.map((f) => (
                <tr key={f.n} className={f.live ? 'bg-fondo' : undefined}>
                  <Td>
                    <b>{f.n}</b>{' '}
                    <span className="text-suave">
                      {fDia(f.lunes)}
                      {f.live ? ' · en curso' : ''}
                    </span>
                  </Td>
                  <Td>{f.fase}</Td>
                  <Td>
                    <progress className="mr-2 w-16" max={100} value={Math.min(100, f.pct)} aria-hidden="true" />
                    {fN(f.ak)} / {fR(f.pk)} km <span className="text-suave">({fR(f.pct)}%)</span>
                  </Td>
                  <Td>{f.q == null ? '–' : f.q ? <Si /> : <No />}</Td>
                  <Td>
                    <Larga l={f.l} />
                  </Td>
                  <Td>
                    <Carrera rc={f.rc} />
                  </Td>
                  <Td>{f.plan ? `${f.done}/${f.plan}` : '–'}</Td>
                  <Td>{f.sesiones ? `${f.sesionesHechas ?? 0}/${f.sesiones}` : '–'}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
          <p className="text-suave mt-2 text-xs">
            Sesión clave = el miércoles se corrió. Larga ✓ si llegaste al 85 % de lo previsto. «Días con entreno» cuenta
            los días del plan (sin descansos ni libres) en los que hubo actividad; «Sesiones hechas» cuenta cada sesión, sin
            dar dos por hechas con una sola actividad.
          </p>
        </>
      ) : (
        <EmptyState>El plan aún no ha empezado</EmptyState>
      )}
    </Card>
  );
}
