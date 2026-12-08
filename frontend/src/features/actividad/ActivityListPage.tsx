import { useState } from 'react';
import type { Esquemas, Vistas } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { Input, Select } from '@/components/common/Field';
import { Metric } from '@/components/common/MetricCard';
import { ConVistas } from '@/components/common/QueryView';
import { EmptyState } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFuente } from '@/data/context';
import { useFicha } from '@/features/fichas/useFicha';
import { cn } from '@/utils/cn';
import { fD, fMiles, fN, fP, fT } from '@/utils/format';
import { ActivityCharts } from './ActivityCharts';
import { ActivityComparison } from './ActivityComparison';
import { combinacion, FILTROS_INICIALES, listaFiltrada, nombreTipo, type Filtros, type Orden } from './hooks/filtros';
import { avisoLista, marcar } from './hooks/seleccion';

const PERIODOS = [
  [30, '30 días'],
  [90, '90 días'],
  [0, 'Todo'],
] as const;
const PASO = 20;

/** Los filtros se conservan al cambiar de pestaña, como en la web de siempre. */
let recordados: Filtros = FILTROS_INICIALES;
const recordar = (f: Filtros) => {
  recordados = f;
};

function Fila({
  v,
  a,
  marcada,
  apagada,
  onPress,
}: {
  v: Vistas;
  a: Esquemas['FilaLista'];
  marcada: boolean | null;
  apagada: boolean;
  onPress(): void;
}) {
  const t = nombreTipo(v, a.tipo);
  return (
    <button
      type="button"
      role={marcada === null ? undefined : 'checkbox'}
      aria-checked={marcada === null ? undefined : marcada}
      onClick={onPress}
      className={cn(
        'bg-tarjeta border-borde flex w-full flex-wrap items-center gap-3 rounded-xl border p-3 text-left',
        marcada && 'outline-acento outline-2',
        apagada && 'opacity-45',
      )}
    >
      <span
        aria-hidden="true"
        className="grid size-10 place-items-center rounded-lg text-xl"
        style={{ background: `${t.color}22` }}
      >
        {t.icono}
      </span>
      <span className="min-w-0 flex-1">
        <b className="block truncate">{a.nombre || t.nombre}</b>
        <span className="text-suave text-xs">
          {fD(a.inicio)} · {a.inicio.slice(11, 16)} · {t.nombre}
        </span>
      </span>
      <span className="flex flex-wrap gap-4 text-right">
        {a.distancia > 0 && <Cifra valor={fN(a.distancia / 1000, 2)} unidad="km" />}
        <Cifra valor={fT(a.duracion)} unidad="tiempo" />
        {a.carrera && <Cifra valor={fP(a.velocidad)} unidad="/km" soloAncho />}
        {a.fc ? <Cifra valor={Math.round(a.fc)} unidad="bpm" soloAncho /> : null}
      </span>
    </button>
  );
}

/** «soloAncho»: en el móvil no cabe y el nombre de la actividad se cortaba. */
const Cifra = ({ valor, unidad, soloAncho }: { valor: string | number; unidad: string; soloAncho?: boolean }) => (
  <span className={cn(soloAncho && 'max-sm:hidden')}>
    <b className="block">{valor}</b>
    <span className="text-suave text-xs">{unidad}</span>
  </span>
);

function Actividades({ v }: { v: Vistas }) {
  const fuente = useFuente();
  const { abrirActividad } = useFicha();
  const [filtros, setFiltros] = useState(recordados);
  const [cuantas, setCuantas] = useState(PASO);
  const [comparar, setComparar] = useState<{ sel: Esquemas['FilaLista'][]; aviso: string | null } | null>(null);
  const [pareja, setPareja] = useState<[number, number] | null>(null);
  const conectado = fuente.modo === 'conectado';

  const cambiar = (c: Partial<Filtros>) => {
    const nuevos = { ...filtros, ...c };
    recordar(nuevos);
    setFiltros(nuevos);
    setCuantas(PASO);
  };
  const { periodo, combo } = combinacion(v, filtros);
  if (!periodo || !combo) return <EmptyState>Todavía no hay actividades.</EmptyState>;
  const lista = listaFiltrada(v, filtros);
  const t = combo.totales;
  const nombre = (tipo: string | null) => nombreTipo(v, tipo).nombre;
  const aviso = comparar && (comparar.aviso ?? avisoLista(lista, comparar.sel, nombre));
  const resto = lista.length - cuantas;
  const kpis = [
    [t.n, 'Entrenamientos', `${t.dias} días activos`],
    [`${fN(t.km, 0)} km`, 'Distancia total', ''],
    [`${fN(t.horas)} h`, 'Tiempo total', `${fMiles(t.kcal)} kcal`],
    [t.rk ? `${fP(t.rk / t.rt)} /km` : '–', 'Ritmo medio carrera', `${t.carreras} carreras`],
  ] as const;

  return (
    <>
      <div className="mt-3.5 flex flex-wrap gap-1.5" role="group" aria-label="Periodo">
        {PERIODOS.map(([dias, texto]) => (
          <Button
            key={dias}
            aria-pressed={filtros.dias === dias}
            variante={filtros.dias === dias ? 'principal' : 'secundario'}
            onClick={() => cambiar({ dias, tipo: 'all' })}
          >
            {texto}
          </Button>
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-1.5" role="group" aria-label="Tipo de actividad">
        {[{ tipo: 'all', n: periodo.total }, ...periodo.tipos].map(({ tipo, n }) => (
          <Button
            key={tipo}
            aria-pressed={filtros.tipo === tipo}
            variante={filtros.tipo === tipo ? 'principal' : 'secundario'}
            onClick={() => cambiar({ tipo })}
          >
            {tipo === 'all' ? 'Todos' : nombreTipo(v, tipo).nombre} <em className="not-italic opacity-70">{n}</em>
          </Button>
        ))}
      </div>
      <Grid>
        {kpis.map(([valor, texto, nota]) => (
          <Card key={texto} className="md:col-span-3">
            <Metric valor={valor} texto={texto} nota={nota || undefined} />
          </Card>
        ))}
        <ActivityCharts v={v} combo={combo} />
      </Grid>
      <div className="my-3 flex flex-wrap gap-2">
        <Input
          className="flex-1"
          placeholder="Buscar por nombre, tipo o lugar…"
          aria-label="Buscar actividades"
          value={filtros.busqueda}
          onChange={(e) => cambiar({ busqueda: e.target.value })}
        />
        <Select
          value={filtros.orden}
          aria-label="Ordenar"
          onChange={(e) => cambiar({ orden: e.target.value as Orden })}
        >
          <option value="date">Más recientes</option>
          <option value="dist">Mayor distancia</option>
          <option value="dur">Mayor duración</option>
          <option value="cal">Más calorías</option>
        </Select>
        <Button
          disabled={!conectado}
          title={conectado ? undefined : 'Requiere conexión'}
          onClick={() => setComparar(comparar ? null : { sel: [], aviso: null })}
        >
          {!conectado ? 'Comparar: Requiere conexión' : comparar ? 'Salir de comparar' : 'Comparar entrenamientos'}
        </Button>
      </div>
      <ul className="grid gap-2">
        {lista.slice(0, cuantas).map((a) => {
          const marcada = comparar ? comparar.sel.some((x) => x.id === a.id) : null;
          const primera = comparar?.sel[0];
          return (
            <li key={a.id}>
              <Fila
                v={v}
                a={a}
                marcada={marcada}
                apagada={!marcada && !!primera && primera.tipo !== a.tipo}
                onPress={() => (comparar ? setComparar(marcar(comparar.sel, a, nombre)) : abrirActividad(a.id))}
              />
            </li>
          );
        })}
      </ul>
      {!lista.length && <EmptyState>Nada que mostrar</EmptyState>}
      {resto > 0 && (
        <div className="my-4 text-center">
          <Button onClick={() => setCuantas((n) => n + PASO)}>
            Ver {Math.min(PASO, resto)} más (quedan {resto})
          </Button>
        </div>
      )}
      {comparar && (
        <div className="bg-tarjeta border-borde sticky bottom-2 mt-3 flex flex-wrap items-center justify-between gap-2 rounded-xl border p-3 shadow-lg">
          <div>
            <b>{comparar.sel.length} de 2 marcadas</b>
            {comparar.sel[0] && ` · ${nombre(comparar.sel[0].tipo)}`}
            <p className="text-suave text-xs">
              {comparar.sel.length < 2
                ? 'Toca dos actividades del mismo deporte. La más antigua será la referencia.'
                : 'Listas para comparar.'}
            </p>
            {aviso && (
              <p role="status" className="text-warn text-xs">
                {aviso}
              </p>
            )}
          </div>
          <div className="flex gap-2">
            <Button
              variante="principal"
              disabled={comparar.sel.length < 2}
              onClick={() => {
                const [a, b] = comparar.sel;
                if (a && b) setPareja([a.id, b.id]);
              }}
            >
              Comparar
            </Button>
            <Button onClick={() => setComparar(null)}>Cancelar</Button>
          </div>
        </div>
      )}
      {pareja && (
        <ActivityComparison
          v={v}
          a={pareja[0]}
          b={pareja[1]}
          onClose={() => {
            setPareja(null);
            setComparar({ sel: [], aviso: null });
          }}
        />
      )}
    </>
  );
}

export function ActivityListPage() {
  return <ConVistas>{(v) => <Actividades v={v} />}</ConVistas>;
}
