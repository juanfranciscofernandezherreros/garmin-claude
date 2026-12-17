// Spec 0106 (T033): editor explícito del borrador del plan propio. Nada se rellena solo: cada entrada la escribe la
// persona (sección, clave y datos en JSON) y el plan solo se publica tras confirmarlo; si está incompleto, el
// servidor lo rechaza sin escribir nada. Ningún dato sale a otro sitio que no sea la API.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useId, useState } from 'react';
import { comoApiError } from '@/api/errors';
import { claves } from '@/api/queryKeys';
import type { SeccionPlan } from '@/api/types';
import { ErrorState, LoadingSkeleton } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';

const SECCIONES: { valor: SeccionPlan; nombre: string }[] = [
  { valor: 'carreras', nombre: 'Carreras' },
  { valor: 'semanas', nombre: 'Semanas' },
  { valor: 'detalle', nombre: 'Detalle de sesiones' },
  { valor: 'dias', nombre: 'Días' },
  { valor: 'textos', nombre: 'Textos y objetivo' },
];
const campo = 'border-borde bg-fondo text-texto w-full rounded-lg border px-3 py-2';

export function PlanBorrador() {
  const fuente = useFuente();
  const cliente = useQueryClient();
  const id = useId();
  const borrador = useQuery({ queryKey: claves.borrador, queryFn: ({ signal }) => fuente.borrador.leer(signal) });
  const [seccion, setSeccion] = useState<SeccionPlan>('carreras');
  const [clave, setClave] = useState('');
  const [texto, setTexto] = useState('');
  const [confirmar, setConfirmar] = useState(false);
  const [aviso, setAviso] = useState('');
  const version = borrador.data?.version ?? 0;
  const releer = () => cliente.invalidateQueries({ queryKey: claves.borrador });
  const alFallar = (e: unknown) => setAviso(comoApiError(e).message);

  const poner = useMutation({
    mutationFn: () => {
      let valor: unknown;
      try {
        valor = JSON.parse(texto);
      } catch {
        throw new Error('Los datos tienen que ser JSON válido.');
      }
      return fuente.borrador.poner(seccion, clave.trim(), valor, version);
    },
    onSuccess: () => {
      setAviso('Guardado en el borrador.');
      setClave('');
      setTexto('');
      void releer();
    },
    onError: alFallar,
  });
  const quitar = useMutation({
    mutationFn: ({ s, c }: { s: SeccionPlan; c: string }) => fuente.borrador.quitar(s, c, version),
    onSuccess: () => void releer(),
    onError: alFallar,
  });
  const publicar = useMutation({
    mutationFn: () => fuente.borrador.publicar(version),
    onSuccess: () => {
      setAviso('Plan publicado.');
      void cliente.invalidateQueries();
    },
    onError: alFallar,
  });

  if (borrador.isPending) return <LoadingSkeleton />;
  if (borrador.error) return <ErrorState error={borrador.error} onRetry={() => void borrador.refetch()} />;
  const contenido = (borrador.data?.contenido ?? {}) as Record<string, Record<string, unknown>>;
  const entradas = Object.entries(contenido).flatMap(([s, cs]) => Object.keys(cs).map((c) => ({ s, c })));

  return (
    <div className="grid gap-4">
      <h3 className="font-semibold">Borrador del plan</h3>
      {entradas.length === 0 ? (
        <p className="text-suave">El borrador está vacío.</p>
      ) : (
        <ul className="grid gap-1.5" aria-label="Entradas del borrador">
          {entradas.map(({ s, c }) => (
            <li key={`${s}/${c}`} className="flex flex-wrap items-center justify-between gap-2">
              <span className="min-w-0 break-words">
                {SECCIONES.find((x) => x.valor === s)?.nombre ?? s} · {c}
              </span>
              <Button onClick={() => quitar.mutate({ s: s as SeccionPlan, c })} disabled={quitar.isPending}>
                Quitar
              </Button>
            </li>
          ))}
        </ul>
      )}
      <form
        className="grid gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          setAviso('');
          poner.mutate();
        }}
      >
        <label htmlFor={`${id}-seccion`}>Sección</label>
        <select
          id={`${id}-seccion`}
          className={campo}
          value={seccion}
          onChange={(e) => setSeccion(e.target.value as SeccionPlan)}
        >
          {SECCIONES.map((x) => (
            <option key={x.valor} value={x.valor}>
              {x.nombre}
            </option>
          ))}
        </select>
        <label htmlFor={`${id}-clave`}>Clave</label>
        <input
          id={`${id}-clave`}
          className={campo}
          required
          maxLength={200}
          value={clave}
          onChange={(e) => setClave(e.target.value)}
        />
        <label htmlFor={`${id}-datos`}>Datos (JSON)</label>
        <textarea
          id={`${id}-datos`}
          className={campo}
          required
          rows={4}
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
        />
        <Button type="submit" variante="principal" disabled={poner.isPending || !clave.trim() || !texto.trim()}>
          Guardar en el borrador
        </Button>
      </form>
      {entradas.length > 0 && (
        <div className="grid gap-2">
          <label className="flex items-start gap-2">
            <input type="checkbox" checked={confirmar} onChange={(e) => setConfirmar(e.target.checked)} />
            <span>Quiero publicar este borrador como mi plan. Si le falta algo, no se publicará nada.</span>
          </label>
          <Button
            variante="principal"
            disabled={!confirmar || publicar.isPending}
            onClick={() => {
              setAviso('');
              publicar.mutate();
            }}
          >
            Publicar el plan
          </Button>
        </div>
      )}
      <p role="status" aria-live="polite" className="text-suave min-h-6">
        {aviso}
      </p>
    </div>
  );
}
