import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { claves } from '@/api/queryKeys';
import type { Registro, Vistas, VistasParciales } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { ConParciales } from '@/components/common/QueryView';
import { ErrorState, LoadingSkeleton } from '@/components/common/States';
import { useFuente } from '@/data/context';
import { hoyIso } from '@/utils/dates';
import { Datos } from './Datos';
import { RegistroDia } from './RegistroDia';
import { Semanas } from './Semanas';
import { Simulador } from './Simulador';

// Spec 0106 (P6): sin plan (completas null) se apunta igual; sin la sesión prevista ni las semanas del plan
function Contenido({
  v,
  completas,
  registros,
}: {
  v: VistasParciales;
  completas: Vistas | null;
  registros: Registro[];
}) {
  const fuente = useFuente();
  const cliente = useQueryClient();
  const [fecha, setFecha] = useState(hoyIso());
  const alTerminar = () => cliente.invalidateQueries({ queryKey: claves.seguimiento });
  const guardar = useMutation({ mutationFn: (r: Registro) => fuente.seguimiento.guardar(r), onSuccess: alTerminar });
  const borrar = useMutation({ mutationFn: (f: string) => fuente.seguimiento.borrar(f), onSuccess: alTerminar });
  const registro = registros.find((r) => r.fecha === fecha);
  // Van por fecha: la última anotación de cada ejercicio es la que queda
  const anteriores = Object.fromEntries(
    registros
      .filter((r) => r.fecha < fecha)
      .flatMap((r) => r.datos.ejercicios ?? [])
      .filter((e) => e.peso)
      .map((e) => [e.nombre, `${e.peso}${e.reps ? ` × ${e.reps}` : ''}`]),
  );
  return (
    <Grid>
      <RegistroDia
        anteriores={anteriores}
        hechas={v.hechas[fecha] ?? []}
        key={`${fecha}-${registro ? 'guardado' : 'nuevo'}`}
        fecha={fecha}
        onFecha={(f) => {
          guardar.reset();
          setFecha(f);
        }}
        dia={completas?.agenda.find((d) => d.fecha === fecha)}
        inicial={registro?.datos}
        enviando={guardar.isPending}
        mensaje={guardar.error ? `No se ha guardado. ${guardar.error.message}` : guardar.isSuccess ? 'Guardado.' : ''}
        onGuardar={(datos) => guardar.mutate({ fecha, datos })}
        onBorrar={registro ? () => borrar.mutate(fecha) : undefined}
      />
      {completas && <Semanas v={completas} registros={registros} onElegir={setFecha} />}
      <Simulador />
      <Datos registros={registros} />
    </Grid>
  );
}

export function SeguimientoPage() {
  const fuente = useFuente();
  const lista = useQuery({
    queryKey: claves.seguimiento,
    queryFn: ({ signal }) => fuente.seguimiento.listar(signal),
  });
  if (lista.isPending) return <LoadingSkeleton />;
  if (lista.isError && !lista.data)
    return (
      <Grid>
        <Card className="md:col-span-12">
          <ErrorState error={lista.error} onRetry={() => void lista.refetch()} />
        </Card>
      </Grid>
    );
  return (
    <ConParciales>
      {(v, _hoy, completas) => <Contenido v={v} completas={completas} registros={lista.data ?? []} />}
    </ConParciales>
  );
}
