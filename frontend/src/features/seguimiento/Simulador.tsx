import { useState } from 'react';
import { Card } from '@/components/common/Card';
import { Input } from '@/components/common/Field';
import { Table, Td, Th } from '@/components/common/Table';
import { leerTiempo, paso, reloj } from './reglas';

const COMPARAR = ['2:00', '2:05', '2:10', '2:15', '2:20'];
const PASOS = [5, 10, 15, 20, 21.0975];

export function Simulador() {
  const [texto, setTexto] = useState('2:09:00');
  const total = leerTiempo(texto);
  const filas = total ? [texto, ...COMPARAR.filter((c) => leerTiempo(c) !== total)] : COMPARAR;
  return (
    <Card title="Simulador de la media" className="md:col-span-12">
      <label className="flex flex-wrap items-center gap-2 text-sm">
        Tu tiempo objetivo (h:mm o h:mm:ss)
        <Input className="w-32" value={texto} onChange={(e) => setTexto(e.target.value)} />
      </label>
      {total ? (
        <p className="mt-2">
          Ritmo medio <strong>{reloj(total / 21.0975)}/km</strong>. En el reloj busca unos{' '}
          <strong>{reloj(total / 21.25)}/km</strong>, porque suele medir unos 150 m de más. Primeros 3 km (subida):{' '}
          {reloj(paso(total, 3) / 3)}/km; del 5 al 14 (bajada): {reloj((paso(total, 14) - paso(total, 5)) / 9)}/km.
        </p>
      ) : (
        <p role="alert" className="text-warn mt-2">
          Escribe un tiempo como 2:10 o 2:09:59.
        </p>
      )}
      <Table etiqueta="Tiempos de paso según el objetivo" className="mt-2">
        <thead>
          <tr>
            <Th>Objetivo</Th>
            <Th>Ritmo</Th>
            <Th>km 5</Th>
            <Th>km 10</Th>
            <Th>km 15</Th>
            <Th>km 20</Th>
            <Th>Meta</Th>
          </tr>
        </thead>
        <tbody>
          {filas.map((f) => {
            const t = leerTiempo(f) ?? 0;
            return (
              <tr key={f} className={t === total ? 'font-semibold' : ''}>
                <Td>{f}</Td>
                <Td>{reloj(t / 21.0975)}</Td>
                {PASOS.map((km) => (
                  <Td key={km}>{reloj(paso(t, km))}</Td>
                ))}
              </tr>
            );
          })}
        </tbody>
      </Table>
      <p className="text-suave mt-2 text-xs">
        Reparto según el perfil aproximado de una edición anterior. El recorrido de 2027 no está publicado.
      </p>
    </Card>
  );
}
