// El contenido es texto: React lo escapa, así que ningún artículo puede meter HTML ni scripts.
import { Link, useParams } from 'react-router';
import type { Esquemas, Vistas } from '@/api/types';
import { Card, Grid } from '@/components/common/Card';
import { ConVistas } from '@/components/common/QueryView';
import { EmptyState } from '@/components/common/States';
import { Button } from '@/components/ui/button';
import { useFicha } from '@/features/fichas/useFicha';
import { diaMes } from '@/utils/dates';
import { fD } from '@/utils/format';

function Bloque({ b }: { b: Esquemas['BloqueArticulo'] }) {
  const { abrirSesion } = useFicha();
  if (b.tipo === 'apartado') return <h3 className="mt-4 text-base font-semibold">{b.texto}</h3>;
  if (b.tipo === 'parrafo') return <p className="mt-2">{b.texto}</p>;
  if (b.tipo === 'lista') {
    return (
      <ul className="mt-2 list-disc pl-5">
        {b.elementos?.map((x, i) => (
          <li key={i}>{x}</li>
        ))}
      </ul>
    );
  }
  // Cada fila es una ficha: se lee igual en el móvil, sin tablas anchas
  if (b.tipo === 'tabla') {
    return (
      <div className="mt-2 grid gap-2 sm:grid-cols-2">
        {b.filas?.map((f, i) => (
          <div key={i} className="border-borde rounded-lg border p-2">
            <b className="block">{f[0]}</b>
            {f.slice(1).map((celda, j) => (
              <span key={j} className="block">
                <span className="text-suave text-xs">{b.cabecera?.[j + 1]}</span> {celda}
              </span>
            ))}
          </div>
        ))}
      </div>
    );
  }
  if (b.tipo === 'fechas') {
    return (
      <div className="mt-2 flex flex-wrap items-center gap-2">
        <span className="text-suave">{b.titulo}</span>
        {b.dias?.length ? (
          b.dias.map((d) => (
            <Button key={d.fecha} onClick={() => abrirSesion(d.fecha)} title="Ver la sesión">
              {diaMes(d.fecha)} · {d.label}
            </Button>
          ))
        ) : (
          <span className="text-suave">No hay ninguno en el calendario.</span>
        )}
      </div>
    );
  }
  return null;
}

function Articulos({ v }: { v: Vistas }) {
  const { id } = useParams();
  const abierto = v.articulos.find((a) => a.id === id);
  if (abierto) {
    return (
      <Grid>
        <Card className="md:col-span-12">
          <article className="max-w-prose break-words">
            <Link to="/articulos" className="text-acento underline">
              ← Todos los artículos
            </Link>
            <h2 className="mt-2 text-xl font-bold">{abierto.titulo}</h2>
            <p className="text-suave">{fD(abierto.fecha)}</p>
            {abierto.bloques.map((b, i) => (
              <Bloque key={i} b={b} />
            ))}
          </article>
        </Card>
      </Grid>
    );
  }
  return (
    <Grid>
      <Card title="Artículos" className="md:col-span-12">
        {v.articulos.length ? (
          <ul className="grid gap-2">
            {v.articulos.map((a) => (
              <li key={a.id}>
                <Link
                  to={`/articulos/${encodeURIComponent(a.id)}`}
                  className="border-borde block rounded-lg border p-3"
                >
                  <b className="block">{a.titulo}</b>
                  <span className="block">{a.resumen}</span>
                  <small className="text-suave">{fD(a.fecha)} · Leer →</small>
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <EmptyState>Todavía no hay artículos. Pídele a Claude que escriba uno.</EmptyState>
        )}
      </Card>
    </Grid>
  );
}

export function ArticulosPage() {
  return <ConVistas>{(v) => <Articulos v={v} />}</ConVistas>;
}
