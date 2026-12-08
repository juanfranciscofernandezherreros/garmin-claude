import { Menu, Moon, Sun, SunMoon, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router';
import { PESTANAS } from '@/app/tabs';
import { OfflineIndicator } from '@/components/common/OfflineIndicator';
import { useFuente } from '@/data/context';
import { useDashboard, useVistas } from '@/data/queries';
import { cn } from '@/utils/cn';
import { fD, fFechaHora } from '@/utils/format';
import { Fichas } from '@/features/fichas/Fichas';
import { SyncButton } from './SyncButton';
import { NOMBRE_TEMA, useTheme } from './useTheme';

const ICONO = { '': SunMoon, light: Sun, dark: Moon };

export function AppLayout() {
  const fuente = useFuente();
  const dashboard = useDashboard();
  const vistas = useVistas();
  const { tema, cambiar } = useTheme();
  const [abierto, setAbierto] = useState(false);
  const boton = useRef<HTMLButtonElement>(null);
  const { pathname } = useLocation();
  const Icono = ICONO[tema];

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' });
  }, [pathname]);

  useEffect(() => {
    if (!abierto) return;
    const tecla = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      setAbierto(false);
      boton.current?.focus();
    };
    document.addEventListener('keydown', tecla);
    return () => document.removeEventListener('keydown', tecla);
  }, [abierto]);

  const objetivo = vistas.data?.views.planPestana.media;
  const contradicciones = vistas.data?.views.coherencia ?? [];
  const fallo = (dashboard.error ?? vistas.error) && (dashboard.data || vistas.data);

  return (
    <>
      <a href="#contenido" className="bg-acento text-sobre-acento sr-only z-50 p-2 focus:not-sr-only focus:fixed">
        Saltar al contenido
      </a>
      <header className="bg-fondo/90 border-borde sticky top-0 z-20 border-b backdrop-blur">
        <div className="mx-auto flex max-w-[1180px] flex-wrap items-center gap-3 px-4 py-2.5">
          <div className="mr-auto min-w-0">
            <h1 className="text-lg leading-tight font-bold">Mis entrenamientos</h1>
            <small className="text-suave block text-xs">
              {objetivo ? `Media de Madrid · ${fD(objetivo.fecha)}` : 'Media de Madrid'}
              {dashboard.data && ` · actualizado ${fFechaHora(dashboard.data.generated_at)}`}
            </small>
          </div>
          <nav
            id="secciones"
            aria-label="Secciones"
            className={cn('order-last w-full lg:order-none lg:block lg:w-auto', abierto ? 'block' : 'hidden')}
          >
            <ul className="flex flex-col gap-1 lg:flex-row lg:flex-wrap">
              {PESTANAS.map((p) => (
                <li key={p.ruta}>
                  <NavLink
                    to={`/${p.ruta}`}
                    onClick={() => setAbierto(false)}
                    className={({ isActive }) =>
                      cn('block rounded-lg px-2.5 py-1.5', isActive ? 'bg-acento text-sobre-acento' : 'text-suave')
                    }
                  >
                    {p.nombre}
                  </NavLink>
                </li>
              ))}
            </ul>
          </nav>
          <button
            type="button"
            onClick={cambiar}
            className="border-borde bg-tarjeta rounded-lg border p-2"
            aria-label={`Cambiar tema (ahora ${NOMBRE_TEMA[tema]})`}
            title={`Tema: ${NOMBRE_TEMA[tema]}`}
          >
            <Icono className="size-4" aria-hidden="true" />
          </button>
          <button
            ref={boton}
            type="button"
            onClick={() => setAbierto((v) => !v)}
            aria-controls="secciones"
            aria-expanded={abierto}
            aria-label={abierto ? 'Cerrar el menú' : 'Abrir el menú'}
            className="border-borde bg-tarjeta rounded-lg border p-2 lg:hidden"
          >
            {abierto ? <X className="size-4" aria-hidden="true" /> : <Menu className="size-4" aria-hidden="true" />}
          </button>
        </div>
      </header>
      <main id="contenido" className="mx-auto max-w-[1180px] px-4 pb-24">
        {fuente.modo === 'snapshot' && fuente.generado && <OfflineIndicator generado={fuente.generado} />}
        {dashboard.data?.capabilities.reiniciar === true && (
          <p role="status" className="border-warn bg-tarjeta mt-3 rounded-lg border px-3 py-2">
            El programa del dashboard se ha actualizado: cierra su ventana y vuelve a abrir «Abrir dashboard.bat».
          </p>
        )}
        {fallo && (
          <p role="status" className="text-warn mt-3 text-sm">
            No se han podido consultar los datos. Se muestran los últimos disponibles.
          </p>
        )}
        {contradicciones.length > 0 && (
          <details className="border-warn bg-tarjeta mt-3 rounded-lg border px-3 py-2">
            <summary>
              El plan tiene {contradicciones.length} {contradicciones.length > 1 ? 'contradicciones' : 'contradicción'}
            </summary>
            <ul className="list-disc pl-5">
              {contradicciones.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </details>
        )}
        <Outlet />
        {dashboard.data && (
          <footer className="text-suave mt-6 text-center text-xs">
            Datos de Garmin Connect · {dashboard.data.data.length} actividades
            {fuente.modo === 'conectado' && (
              <>
                {' · '}
                <button
                  type="button"
                  className="text-acento underline"
                  onClick={() => {
                    void dashboard.refetch();
                    void vistas.refetch();
                  }}
                >
                  Volver a leer
                </button>
              </>
            )}
          </footer>
        )}
      </main>
      <Fichas />
      {fuente.modo === 'conectado' && dashboard.data?.capabilities.sincronizar === true && <SyncButton />}
    </>
  );
}
