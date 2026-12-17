// Vista previa de una sesión: revisar, corregir y, solo con confirmación, crearla en Garmin (spec 0098).
import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Link } from 'react-router';
import { comoApiError } from '@/api/errors';
import { Card, Grid } from '@/components/common/Card';
import { ConfirmDialog } from '@/components/common/ConfirmDialog';
import { Input, Select } from '@/components/common/Field';
import { Button } from '@/components/ui/button';
import { useVistas } from '@/data/queries';
import { fDiaLargo } from '@/utils/format';
import { publicarSesion, reprogramarSesion, type Publicacion, type Resultado, type Sesion } from './api';
import { EditorPasos } from './EditorPasos';
import { aBorrador, aPasos } from './pasos';
import { usePendientes, useRecarga } from './usePublicaciones';

const COLOR = {
  en_progreso: 'border-warn',
  programado: 'border-ok',
  creado_sin_programar: 'border-warn',
  resultado_desconocido: 'border-warn',
  fallido: 'border-bad',
} as const;
const TITULO = {
  en_progreso: 'En curso',
  programado: 'Creado y programado',
  creado_sin_programar: 'Creado, sin programar',
  resultado_desconocido: 'Resultado desconocido',
  fallido: 'No se ha creado',
} as const;

const SIN_CONFIRMAR =
  'El envío ya no figura en curso y no se puede confirmar cómo ha terminado. Míralo en Garmin Connect antes de continuar.';

type Props = {
  importacionId: string;
  sesion: Sesion;
  resultado?: Resultado;
  onResultado(r: Resultado): void;
  onVolver(): void;
};

/** Lo confirmado y su clave: si no llega la respuesta, se pregunta otra vez exactamente lo mismo. */
type Envio = { clave: string; cuerpo: Publicacion };

export function RevisionSesion({ importacionId, sesion, resultado, onResultado, onVolver }: Props) {
  const [nombre, setNombre] = useState(sesion.nombre);
  const [fecha, setFecha] = useState(sesion.fecha ?? '');
  const [pasos, setPasos] = useState(() => sesion.pasos.map(aBorrador));
  const [porConfirmar, setPorConfirmar] = useState<Envio | null>(null);
  const [sinRespuesta, setSinRespuesta] = useState<Envio | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [aviso, setAviso] = useState('');
  const enCurso = useRef(false); // una doble pulsación llega antes de que la pantalla cambie
  const titulo = useRef<HTMLHeadingElement>(null);
  // Con un duplicado no se ha enviado nada: se puede corregir la fecha o los pasos y volver a confirmar
  const hecho = resultado !== undefined && resultado.estado !== 'fallido' && !resultado.duplicada;
  const { recargar, fallo: falloRecarga } = useRecarga();
  const consulta = usePendientes();
  const pendientes = consulta.data?.pendientes ?? [];
  // Un envío anterior sin confirmar para ese día: se avisa antes de confirmar otro
  const dudoso = pendientes.some(
    (p) => (p.incierta || p.estado === 'en_progreso') && p.fechaProgramada === porConfirmar?.cuerpo.entrenamiento.fecha,
  );
  // «Ver en PLAN» solo cuando la ficha ya está allí: una operación en curso todavía no aparece
  const delDia = useVistas().data?.views?.planPestana.diasPorFecha[resultado?.fechaProgramada ?? ''];
  const ficha = [...(delDia?.sesiones ?? []), ...(delDia?.pendientes ?? [])].find(
    (s) => s.id === resultado?.idSesionPlan,
  );
  const enPlan = ficha !== undefined;
  // Un duplicado que se estaba enviando: el texto sigue a lo que se lee ahora, nunca a la primera respuesta. Que
  // desaparezca de pendientes no dice cómo acabó: solo se afirma lo que se ve
  const pendiente = pendientes.find((p) => p.idSesionPlan === resultado?.idSesionPlan);
  const leido = !enviando && consulta.data !== undefined && !consulta.isFetching && !consulta.isError;
  let titular = '';
  let mensaje = resultado?.mensaje;
  let enCamino = resultado?.estado === 'en_progreso';
  if (resultado) {
    titular = resultado.duplicada
      ? 'Sesión repetida'
      : resultado.incierta && resultado.estado === 'creado_sin_programar'
        ? 'Creado, programación sin confirmar'
        : TITULO[resultado.estado];
  }
  // Pendientes y PLAN se leen en paralelo: si PLAN ya la tiene programada, manda aunque pendientes aún la dé en curso
  if (enCamino && !enviando && ficha?.estado === 'programada') {
    enCamino = false;
    mensaje = 'Ya tienes esta sesión en esa fecha.';
    if (!resultado?.duplicada) titular = TITULO.programado;
  } else if (enCamino && leido) {
    if (pendiente && pendiente.estado !== 'en_progreso') {
      enCamino = false;
      mensaje = pendiente.mensaje;
    } else if (!pendiente) {
      mensaje = SIN_CONFIRMAR;
    }
  }

  useEffect(() => titulo.current?.focus(), []);

  const revisar = (e: FormEvent) => {
    e.preventDefault();
    const listos = aPasos(pasos);
    if (!nombre.trim()) return setAviso('Falta el nombre.');
    if (!fecha) return setAviso('Falta la fecha.');
    if (typeof listos === 'string') return setAviso(listos);
    setAviso('');
    const entrenamiento = { nombre: nombre.trim(), fecha, deporte: 'carrera' as const, pasos: listos };
    setPorConfirmar({
      clave: crypto.randomUUID(),
      cuerpo: { importacionId, sesionId: sesion.id, confirmada: true, entrenamiento },
    });
  };

  const enviar = async (envio: Envio) => {
    if (enCurso.current) return;
    enCurso.current = true;
    setPorConfirmar(null);
    setEnviando(true);
    setAviso('');
    try {
      onResultado(await publicarSesion(envio.clave, envio.cuerpo));
      setSinRespuesta(null);
    } catch (e) {
      const error = comoApiError(e);
      setAviso(error.message);
      // Sin respuesta, con un fallo del servidor o aún en curso, no se sabe cómo acabó
      setSinRespuesta(['sin_programa', 'sin_base', 'servidor', 'conflicto'].includes(error.clase) ? envio : null);
    } finally {
      // También tras un error: lo guardado puede haber cambiado. Recargar solo lee
      await recargar();
      enCurso.current = false;
      setEnviando(false);
    }
  };

  const reprogramar = async (clave: string) => {
    if (enCurso.current) return;
    enCurso.current = true;
    setEnviando(true);
    setAviso('');
    try {
      onResultado(await reprogramarSesion(clave));
    } catch (e) {
      setAviso(comoApiError(e).message);
    } finally {
      await recargar();
      enCurso.current = false;
      setEnviando(false);
    }
  };

  return (
    <Grid>
      <Card className="md:col-span-12">
        <h2 ref={titulo} tabIndex={-1} className="mb-3 text-base font-semibold">
          Revisar antes de crear
        </h2>
        {sesion.avisos.length > 0 && (
          <ul className="border-warn mb-3 list-disc rounded-lg border py-2 pr-3 pl-7" aria-label="Avisos">
            {sesion.avisos.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
        )}
        <form onSubmit={revisar} className="flex flex-col gap-3" noValidate>
          <fieldset disabled={enviando || hecho || sinRespuesta !== null} className="flex min-w-0 flex-col gap-3">
            <label className="flex flex-col gap-1">
              Nombre
              <Input value={nombre} maxLength={120} onChange={(e) => setNombre(e.target.value)} />
            </label>
            <div className="flex flex-wrap gap-3">
              <label className="flex flex-col gap-1">
                Fecha
                <Input type="date" value={fecha} onChange={(e) => setFecha(e.target.value)} />
              </label>
              <label className="flex flex-col gap-1">
                Deporte
                <Select defaultValue="carrera">
                  <option value="carrera">Carrera</option>
                </Select>
              </label>
            </div>
            <EditorPasos pasos={pasos} onChange={setPasos} />
          </fieldset>
          <div className="flex flex-wrap gap-2">
            <Button
              type="submit"
              variante="principal"
              disabled={enviando || hecho || sinRespuesta !== null}
              aria-busy={enviando}
            >
              {enviando ? 'Creando…' : 'Crear en Garmin'}
            </Button>
            <Button onClick={onVolver} disabled={enviando}>
              Volver a la lista
            </Button>
          </div>
        </form>
        {aviso && (
          <p role="alert" className="text-warn mt-3">
            {aviso}
          </p>
        )}
        {sinRespuesta && (
          <div className="mt-2">
            <p className="text-suave">No repitas la creación: comprueba primero qué ha pasado.</p>
            <Button className="mt-2" disabled={enviando} onClick={() => void enviar(sinRespuesta)}>
              Comprobar el resultado
            </Button>
          </div>
        )}
        {resultado && (
          <div role="status" className={`mt-3 rounded-lg border-2 px-3 py-2 ${COLOR[resultado.estado]}`}>
            <p className="font-semibold">{titular}</p>
            <p>{mensaje}</p>
            {resultado.aviso && <p className="text-warn">{resultado.aviso}</p>}
            {resultado.estado === 'programado' && resultado.fechaProgramada && (
              <p className="text-suave">{fDiaLargo(resultado.fechaProgramada)}</p>
            )}
            {enCamino && (
              <>
                {pendiente && (
                  <p className="text-suave">Al volver a la lista la verás en «Publicaciones pendientes».</p>
                )}
                <Button className="mt-2" onClick={() => void recargar()}>
                  Actualizar estado
                </Button>
              </>
            )}
            {enPlan && (
              <Link
                className="text-acento inline-block min-h-6 underline"
                to={`/plan?sesion=${resultado.fechaProgramada}&entrada=${resultado.idSesionPlan}`}
              >
                Ver en PLAN
              </Link>
            )}
            {resultado.puedeReprogramar && (
              <Button className="mt-2" disabled={enviando} onClick={() => void reprogramar(resultado.idempotencyKey)}>
                {enviando ? 'Programando…' : 'Reintentar la programación'}
              </Button>
            )}
          </div>
        )}
        {falloRecarga && (
          <div className="mt-2">
            <p className="text-warn">No se han podido recargar los datos. La publicación no se repite al recargar.</p>
            <Button className="mt-2" onClick={() => void recargar()}>
              Recargar datos
            </Button>
          </div>
        )}
      </Card>
      <ConfirmDialog
        abierto={porConfirmar !== null}
        titulo="¿Crear esta sesión en Garmin?"
        descripcion={
          porConfirmar
            ? `Se creará «${porConfirmar.cuerpo.entrenamiento.nombre}» en Garmin Connect y se programará el ${fDiaLargo(porConfirmar.cuerpo.entrenamiento.fecha).toLowerCase()}. Solo esta sesión.${dudoso ? ' Ojo: hay un envío sin resolver para ese día; míralo en Garmin Connect antes de crear otro.' : ''}`
            : ''
        }
        confirmar="Sí, crear"
        onCancel={() => setPorConfirmar(null)}
        onConfirm={() => porConfirmar && void enviar(porConfirmar)}
      />
    </Grid>
  );
}
