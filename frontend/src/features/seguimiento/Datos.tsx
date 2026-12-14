import { useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { claves } from '@/api/queryKeys';
import type { Registro } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { aCsv, deCsv } from './reglas';

export function Datos({ registros }: { registros: Registro[] }) {
  const fuente = useFuente();
  const cliente = useQueryClient();
  const [mensaje, setMensaje] = useState('');

  const exportar = () => {
    const url = URL.createObjectURL(new Blob(['\uFEFF', aCsv(registros)], { type: 'text/csv;charset=utf-8' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = 'seguimiento.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  const importar = async (fichero: File) => {
    try {
      const leidos = deCsv(await fichero.text());
      for (const r of leidos) await fuente.seguimiento.guardar(r);
      setMensaje(`Importados ${leidos.length} registros. Los días repetidos se han sustituido.`);
    } catch (e) {
      setMensaje(`No se ha podido importar. ${(e as Error).message}`);
    } finally {
      await cliente.invalidateQueries({ queryKey: claves.seguimiento });
    }
  };

  return (
    <Card title="Tus datos" className="md:col-span-12">
      <p className="text-suave text-sm">Se guardan en la base de tu PC. Hay {registros.length} días registrados.</p>
      <div className="mt-2 flex flex-wrap items-center gap-3">
        <Button onClick={exportar} disabled={!registros.length}>
          Exportar a CSV
        </Button>
        <label className="text-sm">
          Importar CSV{' '}
          <input
            type="file"
            accept=".csv,text/csv"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) void importar(f);
              e.target.value = '';
            }}
          />
        </label>
      </div>
      {mensaje && (
        <p role="status" className="mt-2 text-sm">
          {mensaje}
        </p>
      )}
    </Card>
  );
}
