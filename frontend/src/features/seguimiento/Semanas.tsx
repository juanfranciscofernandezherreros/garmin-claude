import type { Registro, Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Table, Td, Th } from '@/components/common/Table';
import { fD, fN } from '@/utils/format';

const INICIO = '2026-12-14';
const FIN = '2027-03-29';

const media = (v: number[]) => (v.length ? fN(v.reduce((a, b) => a + b, 0) / v.length, 1) : '—');

/** Plan frente a realidad, semana a semana. Los km hechos salen de Garmin; lo demás, de tus registros. */
export function Semanas({ v, registros, onElegir }: { v: Vistas; registros: Registro[]; onElegir(f: string): void }) {
  const semanas = v.semanas.filter((s) => s.lunes >= INICIO && s.lunes <= FIN);
  const maximo = Math.max(...semanas.map((s) => s.km), 1);
  return (
    <Card title="Semana a semana" className="md:col-span-12">
      <Table etiqueta="Plan frente a realidad por semana">
        <thead>
          <tr>
            <Th>Semana</Th>
            <Th>Plan</Th>
            <Th>Hecho</Th>
            <Th>Cumplido</Th>
            <Th>Larga</Th>
            <Th>Sesiones</Th>
            <Th>Carga</Th>
            <Th>Sueño</Th>
            <Th>Fatiga</Th>
            <Th>Dolor máx.</Th>
            <Th>Evolución</Th>
          </tr>
        </thead>
        <tbody>
          {semanas.map((s) => {
            const domingo = new Date(`${s.lunes}T12:00:00`);
            domingo.setDate(domingo.getDate() + 6);
            const fin = domingo.toISOString().slice(0, 10);
            const suyos = registros.filter((r) => r.fecha >= s.lunes && r.fecha <= fin);
            const hecho = v.kmSemanas[s.lunes]?.hecho ?? 0;
            const carga = suyos.reduce((a, r) => a + (r.datos.minutos ?? 0) * (r.datos.rpe ?? 0), 0);
            const valores = (c: 'sueno' | 'fatiga' | 'dolor') =>
              suyos.map((r) => r.datos[c]).filter((x): x is number => x != null);
            const dolor = valores('dolor');
            return (
              <tr key={s.lunes}>
                <Td>
                  <button type="button" className="text-acento underline" onClick={() => onElegir(s.lunes)}>
                    {fD(s.lunes)}
                  </button>
                </Td>
                <Td>{fN(s.km, 1)}</Td>
                <Td>{hecho ? fN(hecho, 1) : '—'}</Td>
                <Td>{hecho && s.km ? `${fN((100 * hecho) / s.km, 0)} %` : '—'}</Td>
                <Td>{s.larga ? fN(Number(s.larga), 1) : '—'}</Td>
                <Td>
                  {suyos.filter((r) => r.datos.estado === 'completado' || r.datos.estado === 'modificado').length}
                </Td>
                <Td>{carga ? fN(carga, 0) : '—'}</Td>
                <Td>{media(valores('sueno'))}</Td>
                <Td>{media(valores('fatiga'))}</Td>
                <Td>{dolor.length ? fN(Math.max(...dolor), 0) : '—'}</Td>
                <Td>
                  <span className="bg-borde relative block h-2 w-32 rounded" aria-hidden="true">
                    <span
                      className="bg-acento/35 absolute inset-y-0 left-0 rounded"
                      style={{ width: `${(100 * s.km) / maximo}%` }}
                    />
                    <span
                      className="bg-acento absolute inset-y-0 left-0 rounded"
                      style={{ width: `${Math.min(100, (100 * hecho) / maximo)}%` }}
                    />
                  </span>
                </Td>
              </tr>
            );
          })}
        </tbody>
      </Table>
      <p className="text-suave mt-2 text-xs">
        Carga = minutos × esfuerzo de tus registros. Menos kilómetros una semana no es un fracaso.
      </p>
    </Card>
  );
}
