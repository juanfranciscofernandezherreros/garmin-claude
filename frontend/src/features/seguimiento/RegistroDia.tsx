import { useState, type FormEvent } from 'react';
import type { RegistroDatos, Vistas } from '@/api/types';
import { Card } from '@/components/common/Card';
import { Input, Select, Textarea } from '@/components/common/Field';
import { Button } from '@/components/ui/button';
import { CONSEJO, reloj, semaforo } from './reglas';

type Dia = Vistas['agenda'][number];
type Hecha = NonNullable<Vistas['hechas'][string]>[number];

/** Un día sin apuntar: lo que Garmin ya sabe de las carreras de ese día. */
function deGarmin(hechas: Hecha[]): RegistroDatos {
  const carreras = hechas.filter((h) => h.tipo === 'running' || h.tipo === 'treadmill_running');
  const base: RegistroDatos = { estado: 'pendiente', enfermo: false, donde: '', comentarios: '' };
  if (!carreras.length) return base;
  const segundos = carreras.reduce((a, h) => a + h.duracion_s, 0);
  const conPulso = carreras.filter((h) => h.fc);
  const pulso = conPulso.reduce((a, h) => a + (h.fc ?? 0) * h.duracion_s, 0);
  const tiempo = conPulso.reduce((a, h) => a + h.duracion_s, 0);
  return {
    ...base,
    estado: 'completado',
    km: Math.round(carreras.reduce((a, h) => a + h.km, 0) * 100) / 100,
    minutos: Math.round(segundos / 60),
    fc_media: tiempo ? Math.round(pulso / tiempo) : null,
  };
}
type Props = {
  fecha: string;
  onFecha(fecha: string): void;
  dia: Dia | undefined;
  inicial: RegistroDatos | undefined;
  enviando: boolean;
  mensaje: string;
  onGuardar(datos: RegistroDatos): void;
  onBorrar?: () => void;
  /** Lo último apuntado de cada ejercicio antes de este día, para ver la progresión. */
  anteriores: Record<string, string>;
  /** Las actividades de Garmin de ese día. */
  hechas: Hecha[];
};

const SESION = [
  ['km', 'Km hechos', 0, 100, 0.1],
  ['minutos', 'Minutos', 0, 600, 1],
  ['fc_media', 'Pulso medio', 30, 230, 1],
  ['fc_max', 'Pulso máximo', 30, 230, 1],
  ['desnivel', 'Desnivel (m)', 0, 5000, 1],
  ['rpe', 'Esfuerzo (0–10)', 0, 10, 1],
  ['geles', 'Geles', 0, 12, 1],
] as const;
const CUERPO = [
  ['sueno', 'Horas de sueño', 0, 16, 0.1],
  ['fatiga', 'Fatiga (0–10)', 0, 10, 1],
  ['dolor', 'Dolor (0–10)', 0, 10, 1],
  ['energia', 'Energía (0–10)', 0, 10, 1],
  ['estres', 'Estrés (0–10)', 0, 10, 1],
] as const;
const COLOR = { verde: 'var(--ok)', amarillo: 'var(--warn)', rojo: 'var(--bad)' } as const;

/** Los ejercicios de la sesión del plan: lo que va detrás de «Fuerza A» o «Fuerza B» en los pasos. */
function ejerciciosDe(dia: Dia | undefined, guardados: RegistroDatos['ejercicios']) {
  const pasos = dia?.pasos ?? [];
  const desde = pasos.findIndex((p) => /^Fuerza [AB]$/.test(p.titulo));
  if (desde < 0) return guardados ?? [];
  return pasos.slice(desde + 1).map(
    (p) =>
      guardados?.find((e) => e.nombre === p.titulo) ?? {
        nombre: p.titulo.slice(0, 80),
        hecho: false,
        peso: '',
        reps: '',
        rir: '',
      },
  );
}

export function RegistroDia({
  fecha,
  onFecha,
  dia,
  inicial,
  enviando,
  mensaje,
  onGuardar,
  onBorrar,
  anteriores,
  hechas,
}: Props) {
  const [datos, setDatos] = useState<RegistroDatos>(() => inicial ?? deGarmin(hechas));
  const [ejercicios, setEjercicios] = useState(() => ejerciciosDe(dia, inicial?.ejercicios));
  const poner = (c: Partial<RegistroDatos>) => setDatos((d) => ({ ...d, ...c }));
  const estado = semaforo(datos);

  const numeros = (campos: typeof SESION | typeof CUERPO) => (
    <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
      {campos.map(([campo, nombre, min, max, step]) => (
        <label key={campo} className="text-suave flex flex-col gap-1 text-xs">
          {nombre}
          <Input
            type="number"
            inputMode="decimal"
            min={min}
            max={max}
            step={step}
            className="text-texto w-full text-sm"
            value={datos[campo] ?? ''}
            onChange={(e) => poner({ [campo]: e.target.value === '' ? null : Number(e.target.value) })}
          />
        </label>
      ))}
    </div>
  );

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    onGuardar({ ...datos, ejercicios });
  };

  return (
    <Card title="Registro del día" className="md:col-span-12">
      <form onSubmit={enviar} className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <Input
            type="date"
            aria-label="Fecha"
            value={fecha}
            onChange={(e) => e.target.value && onFecha(e.target.value)}
          />
          <Select
            aria-label="Estado de la sesión"
            value={datos.estado}
            onChange={(e) => poner({ estado: e.target.value as RegistroDatos['estado'] })}
          >
            <option value="pendiente">Pendiente</option>
            <option value="completado">Completado</option>
            <option value="modificado">Modificado</option>
            <option value="no">No realizado</option>
          </Select>
          <span className="min-w-0 flex-1 font-semibold break-words">{dia?.titulo ?? 'Sin sesión en el plan'}</span>
        </div>
        <h3 className="text-sm font-semibold">Entrenamiento</h3>
        {!inicial && datos.km != null && <p className="text-suave text-sm">Rellenado con Garmin. Revísalo y guarda.</p>}
        {numeros(SESION)}
        {datos.km && datos.minutos ? (
          <p className="text-suave text-sm">Ritmo medio: {reloj((datos.minutos * 60) / datos.km)}/km</p>
        ) : null}
        <h3 className="text-sm font-semibold">Cómo estás</h3>
        {numeros(CUERPO)}
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={!!datos.enfermo} onChange={(e) => poner({ enfermo: e.target.checked })} />
          Estoy enfermo
        </label>
        <p role="status" className="rounded-lg border-l-4 py-1 pl-3" style={{ borderColor: COLOR[estado.color] }}>
          <strong style={{ color: COLOR[estado.color] }}>Semáforo {estado.color}.</strong> {CONSEJO[estado.color]}
          {estado.motivos.length > 0 && <span className="text-suave"> Por: {estado.motivos.join(', ')}.</span>}
        </p>
        {ejercicios.length > 0 && (
          <fieldset className="flex flex-col gap-2">
            <legend className="mb-1 text-sm font-semibold">Fuerza</legend>
            {ejercicios.map((ej, i) => {
              const cambiar = (c: Partial<typeof ej>) =>
                setEjercicios((l) => l.map((x, j) => (j === i ? { ...x, ...c } : x)));
              return (
                <div key={ej.nombre} className="border-borde flex flex-wrap items-center gap-2 border-b pb-2">
                  <label className="flex min-w-48 flex-1 items-center gap-2 text-sm">
                    <input type="checkbox" checked={ej.hecho} onChange={(e) => cambiar({ hecho: e.target.checked })} />
                    <span>
                      {ej.nombre}
                      <span className="text-suave block text-xs">
                        {dia?.pasos.find((p) => p.titulo === ej.nombre)?.texto}
                        {anteriores[ej.nombre] && ` · Última vez: ${anteriores[ej.nombre]}`}
                      </span>
                    </span>
                  </label>
                  {(
                    [
                      ['peso', 'Peso'],
                      ['reps', 'Reps'],
                      ['rir', 'En reserva'],
                    ] as const
                  ).map(([campo, nombre]) => (
                    <Input
                      key={campo}
                      className="w-24 text-sm"
                      maxLength={10}
                      placeholder={nombre}
                      aria-label={`${nombre}: ${ej.nombre}`}
                      value={ej[campo]}
                      onChange={(e) => cambiar({ [campo]: e.target.value })}
                    />
                  ))}
                </div>
              );
            })}
          </fieldset>
        )}
        <Input
          maxLength={200}
          placeholder="Dónde te duele"
          aria-label="Dónde te duele"
          value={datos.donde}
          onChange={(e) => poner({ donde: e.target.value })}
        />
        <Textarea
          rows={3}
          maxLength={2000}
          placeholder="Sensaciones y comentarios"
          aria-label="Sensaciones y comentarios"
          value={datos.comentarios}
          onChange={(e) => poner({ comentarios: e.target.value })}
        />
        <div className="flex flex-wrap items-center gap-2">
          <Button type="submit" variante="principal" disabled={enviando}>
            Guardar
          </Button>
          {onBorrar && <Button onClick={onBorrar}>Borrar el registro</Button>}
          <span role="alert" className="text-suave text-sm">
            {mensaje}
          </span>
        </div>
      </form>
    </Card>
  );
}
