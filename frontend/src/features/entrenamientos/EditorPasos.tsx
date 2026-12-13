// Los pasos de la vista previa: se pueden corregir, quitar y añadir antes de confirmar (spec 0098).
import { Input, Select } from '@/components/common/Field';
import { Button } from '@/components/ui/button';
import type { Paso } from './api';
import { NOMBRE_FIN, NOMBRE_PASO, nuevoPaso, type Borrador } from './pasos';

type Props = { pasos: Borrador[]; onChange(pasos: Borrador[]): void; prefijo?: string };

export function EditorPasos({ pasos, onChange, prefijo = 'Paso' }: Props) {
  const cambiar = (id: number, cambio: Partial<Borrador>) =>
    onChange(pasos.map((p) => (p.id === id ? { ...p, ...cambio } : p)));
  return (
    <ol className="flex flex-col gap-2">
      {pasos.map((p, i) => {
        const nombre = `${prefijo} ${i + 1}`;
        return (
          <li key={p.id} className="border-borde rounded-lg border p-2">
            <fieldset className="flex min-w-0 flex-wrap items-center gap-2">
              <legend className="text-suave text-xs font-medium">{nombre}</legend>
              {p.tipo === 'repeat' ? (
                <label className="flex items-center gap-2">
                  Repeticiones
                  <Input
                    className="w-20"
                    inputMode="numeric"
                    aria-label={`${nombre}: repeticiones`}
                    value={p.repeticiones}
                    onChange={(e) => cambiar(p.id, { repeticiones: e.target.value })}
                  />
                </label>
              ) : (
                <>
                  <Select
                    aria-label={`${nombre}: tipo`}
                    value={p.tipo}
                    onChange={(e) => cambiar(p.id, { tipo: e.target.value as Paso['tipo'] })}
                  >
                    {Object.entries(NOMBRE_PASO).map(([v, t]) => (
                      <option key={v} value={v}>
                        {t}
                      </option>
                    ))}
                  </Select>
                  <Select
                    aria-label={`${nombre}: termina por`}
                    value={p.fin}
                    onChange={(e) => cambiar(p.id, { fin: e.target.value as Paso['fin'] })}
                  >
                    {Object.entries(NOMBRE_FIN).map(([v, t]) => (
                      <option key={v} value={v}>
                        {t}
                      </option>
                    ))}
                  </Select>
                  {p.fin !== 'lap.button' && (
                    <Input
                      className="w-24"
                      inputMode="decimal"
                      aria-label={`${nombre}: ${p.fin === 'time' ? 'segundos' : 'metros'}`}
                      value={p.valor}
                      onChange={(e) => cambiar(p.id, { valor: e.target.value })}
                    />
                  )}
                  <Input
                    className="w-28"
                    placeholder="Rápido m:ss"
                    aria-label={`${nombre}: ritmo rápido`}
                    value={p.rapido}
                    onChange={(e) => cambiar(p.id, { rapido: e.target.value })}
                  />
                  <Input
                    className="w-28"
                    placeholder="Lento m:ss"
                    aria-label={`${nombre}: ritmo lento`}
                    value={p.lento}
                    onChange={(e) => cambiar(p.id, { lento: e.target.value })}
                  />
                </>
              )}
              <Button aria-label={`Quitar ${nombre}`} onClick={() => onChange(pasos.filter((x) => x.id !== p.id))}>
                Quitar
              </Button>
            </fieldset>
            {p.tipo === 'repeat' && (
              <div className="mt-2 pl-3">
                <EditorPasos pasos={p.pasos} prefijo={`${nombre}.`} onChange={(n) => cambiar(p.id, { pasos: n })} />
              </div>
            )}
          </li>
        );
      })}
      <li className="flex flex-wrap gap-2">
        <Button onClick={() => onChange([...pasos, nuevoPaso()])}>
          {prefijo === 'Paso' ? 'Añadir paso' : 'Añadir paso a las series'}
        </Button>
        {prefijo === 'Paso' && <Button onClick={() => onChange([...pasos, nuevoPaso('repeat')])}>Añadir series</Button>}
      </li>
    </ol>
  );
}
