// Spec 0106 (T052): la cuenta propia. Nombre visible, aviso de privacidad, exportar los datos (en el navegador, sin
// enlaces ni servicios externos) y eliminar la cuenta con confirmación escrita. Exportar y eliminar piden volver a
// escribir la contraseña (sesión reciente). No se guarda nada en el navegador ni se registra ningún dato.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useId, useState } from 'react';
import { ApiError, comoApiError } from '@/api/errors';
import { claves } from '@/api/queryKeys';
import { reautenticar } from '@/api/sesion';
import type { PaginaExportacion } from '@/api/types';
import { salirDeLaSesion } from '@/app/providers';
import { ErrorState, LoadingSkeleton } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { useEstado } from '@/data/queries';
import { GarminPersonal } from './GarminPersonal';

const AVISO = 'borrador-1'; // T053: el texto definitivo lo aprueba el propietario antes de abrir el registro
const FRASE = 'ELIMINAR MI CUENTA';
const campo = 'border-borde bg-fondo text-texto w-full rounded-lg border px-3 py-2';
const tarjeta = 'bg-tarjeta border-borde mt-3.5 grid gap-3 rounded-xl border p-5';
const pideContrasena = (e: unknown) => e instanceof ApiError && e.estado === 401 && e.codigo === 'reautenticar';

function Contrasena({ onLista }: { onLista: () => void }) {
  const id = useId();
  const [clave, setClave] = useState('');
  const [fallo, setFallo] = useState('');
  return (
    <form
      className="grid gap-2"
      onSubmit={(e) => {
        e.preventDefault();
        setFallo('');
        void reautenticar(clave).then((ok) => {
          setClave('');
          if (ok) onLista();
          else setFallo('La contraseña no es correcta.');
        });
      }}
    >
      <label htmlFor={`${id}-clave`}>Para continuar, vuelve a escribir tu contraseña</label>
      <input
        id={`${id}-clave`}
        type="password"
        autoComplete="current-password"
        className={campo}
        required
        value={clave}
        onChange={(e) => setClave(e.target.value)}
      />
      <Button type="submit" variante="principal">
        Confirmar
      </Button>
      <p role="alert" className="text-bad min-h-6">
        {fallo}
      </p>
    </form>
  );
}

export function CuentaPage() {
  const fuente = useFuente();
  const consultas = useQueryClient();
  const id = useId();
  const cuenta = useQuery({ queryKey: claves.cuenta, queryFn: ({ signal }) => fuente.cuenta(signal) });
  const propietaria = useEstado().data?.capabilities?.sincronizar === true; // spec 0107
  const [nombre, setNombre] = useState<string | null>(null);
  const [aviso, setAviso] = useState('');
  const [reauth, setReauth] = useState<null | 'exportar' | 'eliminar'>(null);
  const [frase, setFrase] = useState('');
  const [progreso, setProgreso] = useState('');
  const guardar = useMutation({
    mutationFn: () =>
      fuente.gestion.cambiar({ nombre_visible: nombre?.trim() || null, quitar_nombre: !nombre?.trim() }),
    onSuccess: (c) => {
      consultas.setQueryData(claves.cuenta, c);
      setNombre(null);
      setAviso('Guardado.');
    },
    onError: (e) => setAviso(comoApiError(e).message),
  });
  const salud = useMutation({
    mutationFn: (aceptada: boolean) => fuente.gestion.privacidad('salud', aceptada, AVISO),
    onSuccess: (c) => consultas.setQueryData(claves.cuenta, c),
    onError: (e) => setAviso(comoApiError(e).message),
  });

  const exportar = async () => {
    setProgreso('Preparando la exportación…');
    try {
      let ultima: PaginaExportacion = await fuente.gestion.exportar();
      const paginas = [ultima];
      while (ultima.cursor) {
        setProgreso(`Exportando ${ultima.tabla_numero} de ${ultima.total_tablas}…`);
        ultima = await fuente.gestion.exportar(ultima.cursor);
        paginas.push(ultima);
      }
      const datos: Record<string, unknown[]> = {};
      for (const p of paginas) (datos[p.tabla] ??= []).push(...p.filas);
      const url = URL.createObjectURL(new Blob([JSON.stringify(datos, null, 2)], { type: 'application/json' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = 'mis-datos-garmin-claude.json';
      a.click();
      URL.revokeObjectURL(url);
      setProgreso('Exportación descargada en este dispositivo.');
    } catch (e) {
      if (pideContrasena(e)) {
        setProgreso('');
        setReauth('exportar');
      } else setProgreso(comoApiError(e).message);
    }
  };

  const eliminar = async () => {
    try {
      await fuente.gestion.eliminar(FRASE, crypto.randomUUID());
      salirDeLaSesion(consultas);
    } catch (e) {
      if (pideContrasena(e)) setReauth('eliminar');
      else setAviso(comoApiError(e).message);
    }
  };

  if (cuenta.isPending) return <LoadingSkeleton />;
  if (cuenta.error) return <ErrorState error={cuenta.error} onRetry={() => void cuenta.refetch()} />;
  const c = cuenta.data;
  const saludAceptada = c.privacidad.salud?.aceptada === true;
  return (
    <div className="max-w-2xl">
      <section className={tarjeta} aria-labelledby={`${id}-perfil`}>
        <h2 id={`${id}-perfil`} className="text-lg font-semibold">
          Perfil
        </h2>
        <label htmlFor={`${id}-nombre`}>Nombre visible (opcional)</label>
        <input
          id={`${id}-nombre`}
          className={campo}
          maxLength={80}
          value={nombre ?? c.nombre_visible ?? ''}
          onChange={(e) => setNombre(e.target.value)}
        />
        <Button variante="principal" disabled={nombre === null || guardar.isPending} onClick={() => guardar.mutate()}>
          Guardar
        </Button>
      </section>

      <section className={tarjeta} aria-labelledby={`${id}-privacidad`}>
        <h2 id={`${id}-privacidad`} className="text-lg font-semibold">
          Privacidad
        </h2>
        <p className="text-suave">
          Tus datos son solo tuyos: nadie más los ve. Puedes retirar el permiso para datos de salud cuando quieras;
          desde ese momento no se recogen datos nuevos de ese tipo.
        </p>
        <label className="flex items-start gap-2">
          <input type="checkbox" checked={saludAceptada} onChange={(e) => salud.mutate(e.target.checked)} />
          <span>Acepto que se guarden mis datos de salud (peso, sueño, pulso) para mi panel.</span>
        </label>
      </section>

      {propietaria && <GarminPersonal />}

      <section className={tarjeta} aria-labelledby={`${id}-exportar`}>
        <h2 id={`${id}-exportar`} className="text-lg font-semibold">
          Exportar mis datos
        </h2>
        <p className="text-suave">Se descargan en este dispositivo en un fichero JSON. No se envían a ningún sitio.</p>
        {reauth === 'exportar' ? (
          <Contrasena
            onLista={() => {
              setReauth(null);
              void exportar();
            }}
          />
        ) : (
          <Button onClick={() => void exportar()}>Exportar</Button>
        )}
        <p role="status" aria-live="polite" className="text-suave min-h-6">
          {progreso}
        </p>
      </section>

      <section className={`${tarjeta} border-bad`} aria-labelledby={`${id}-eliminar`}>
        <h2 id={`${id}-eliminar`} className="text-lg font-semibold">
          Eliminar mi cuenta
        </h2>
        <p className="text-suave">
          Se borran tu cuenta y todos tus datos. No se puede deshacer. Escribe <b>{FRASE}</b> para confirmarlo.
        </p>
        <label htmlFor={`${id}-frase`} className="sr-only">
          Confirmación
        </label>
        <input id={`${id}-frase`} className={campo} value={frase} onChange={(e) => setFrase(e.target.value)} />
        {reauth === 'eliminar' ? (
          <Contrasena
            onLista={() => {
              setReauth(null);
              void eliminar();
            }}
          />
        ) : (
          <Button variante="peligro" disabled={frase !== FRASE} onClick={() => void eliminar()}>
            Eliminar mi cuenta
          </Button>
        )}
      </section>
      <p role="status" aria-live="polite" className="text-suave mt-3 min-h-6">
        {aviso}
      </p>
    </div>
  );
}
