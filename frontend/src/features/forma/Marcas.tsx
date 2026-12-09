import { useState } from 'react';
import type { Esquemas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { EmptyState } from '@/components/common/States';
import { Table, Td, Th } from '@/components/common/Table';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { fD, fN, fP, fR, fT } from '@/utils/format';

const MEDALLAS = ['🥇', '🥈', '🥉'];

export function Marcas({ marcas, records }: { marcas: Esquemas['Marca'][]; records: Esquemas['Records'] }) {
  const { abrirActividad } = useFicha();
  const [elegida, setElegida] = useState<string>();
  const actual = marcas.find((m) => m.nombre === elegida) ?? marcas[0];
  const { larga, ritmo, desnivel, calorias, vo2 } = records;
  const destacados = [
    larga && { texto: 'Carrera más larga', valor: `${fN(larga.valor, 2)} km`, r: larga },
    ritmo && { texto: 'Mejor ritmo ≥5 km', valor: `${fP(ritmo.valor)} /km`, r: ritmo },
    desnivel && { texto: 'Mayor desnivel', valor: `${Math.round(desnivel.valor)} m`, r: desnivel },
    calorias && { texto: 'Más calorías', valor: `${Math.round(calorias.valor)} kcal`, r: calorias },
    vo2 && { texto: 'Mejor VO2 max', valor: fR(vo2.valor), r: vo2 },
  ].filter((x) => x !== null);

  return (
    <Card title="Mejores marcas" className="md:col-span-12">
      <p className="text-suave mb-2 text-xs">≈ = estimado proporcional (carrera algo más larga)</p>
      {actual ? (
        <>
          <div className="mb-2 flex flex-wrap gap-1.5">
            {marcas.map((m) => (
              <Button
                key={m.nombre}
                variante={m.nombre === actual.nombre ? 'principal' : 'secundario'}
                aria-pressed={m.nombre === actual.nombre}
                onClick={() => setElegida(m.nombre)}
              >
                {m.nombre} {m.top[0] && `${m.top[0].aprox ? '≈ ' : ''}${fT(m.top[0].t)}`}
              </Button>
            ))}
          </div>
          <Table etiqueta={`Mejores marcas en ${actual.nombre}`}>
            <thead>
              <tr>
                {['#', 'Tiempo', 'Ritmo', 'Fecha', 'Carrera', 'Distancia'].map((c) => (
                  <Th key={c}>{c}</Th>
                ))}
              </tr>
            </thead>
            <tbody>
              {actual.top.map((e, i) => (
                <tr key={e.id}>
                  <Td>{MEDALLAS[i] ?? i + 1}</Td>
                  <Td>
                    <b>
                      {e.aprox ? '≈ ' : ''}
                      {fT(e.t)}
                    </b>
                  </Td>
                  <Td>{fP(actual.metros / e.t)} /km</Td>
                  <Td>{fD(e.fecha)}</Td>
                  <Td className="max-w-64 truncate">
                    <button
                      type="button"
                      className="text-acento min-h-6 underline"
                      onClick={() => abrirActividad(e.id)}
                    >
                      {e.nombre || 'Carrera'}
                    </button>
                  </Td>
                  <Td>{fN(e.km, 2)} km</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </>
      ) : (
        <EmptyState>Sin carreras</EmptyState>
      )}
      <div className="mt-2 grid grid-cols-[repeat(auto-fit,minmax(150px,1fr))] gap-2">
        {destacados.map((d) => (
          <button
            key={d.texto}
            type="button"
            className="border-borde rounded-lg border p-2 text-left"
            onClick={() => abrirActividad(d.r.id)}
          >
            <b className="block text-lg">{d.valor}</b>
            <span className="text-suave text-xs">
              {d.texto} · {fD(d.r.fecha)}
            </span>
          </button>
        ))}
      </div>
    </Card>
  );
}
