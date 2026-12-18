import { CircleCheck, Ellipsis, LogOut, Moon, Sun, SunMoon, X } from 'lucide-react';
import { useQueryClient } from '@tanstack/react-query';
import { useEffect, useRef, useState } from 'react';
import { ApiError } from '@/api/errors';
import { cerrarSesion } from '@/api/sesion';
import { SinGarmin } from '@/components/common/States';
import { salirDeLaSesion } from '@/app/providers';
import { NavLink, Outlet, useLocation } from 'react-router';
import { PESTANAS } from '@/app/tabs';
import { useEstado, useVistas } from '@/data/queries';
import { cn } from '@/utils/cn';
import { fD, fFechaHora } from '@/utils/format';
import { Fichas } from '@/features/fichas/Fichas';
import { ICONO_SECCION, RUTAS_BARRA_MOVIL } from './iconos';
import { SyncButton } from './SyncButton';
import { NOMBRE_TEMA, useTheme } from './useTheme';

const ICONO_TEMA = { '': SunMoon, light: Sun, dark: Moon };

const fechaLarga = () => {
  const t = new Date().toLocaleDateString('es', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  return t.charAt(0).toUpperCase() + t.slice(1);
};

function Marca() {
  return (
    <div className="flex items-center gap-2.5 px-1">
      <svg viewBox="0 0 32 32" className="text-acento size-8" fill="none" aria-hidden="true">
        <path
          d="M2 26 12 8l5 9 3-5 10 14"
          stroke="currentColor"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path d="M2 26h28" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" opacity=".45" />
      </svg>
      <span className="text-lg font-bold tracking-tight">Garmin-Claude</span>
    </div>
  );
}

const enlace = ({ isActive }: { isActive: boolean }) =>
  cn(
    'flex items-center gap-3 rounded-[10px] px-3 py-2.5 text-sm font-medium transition-colors',
    isActive
      ? 'bg-acento/15 text-texto [&_svg]:text-acento shadow-[inset_0_0_0_1px_color-mix(in_srgb,var(--ac)_35%,transparent)]'
      : 'text-suave hover:bg-tarjeta2 hover:text-texto',
  );

export function AppLayout() {
  const estado = useEstado();
  const vistas = useVistas();
  const { tema, cambiar } = useTheme();
  const consultas = useQueryClient();
  // Spec 0106: en la nube (https, detrás del BFF) hay sesión que cerrar; en el PC no
  const conSesion = typeof window !== 'undefined' && window.location.protocol === 'https:';
  const salir = async () => {
    try {
      await cerrarSesion();
    } finally {
      salirDeLaSesion(consultas);
    }
  };
  const [mas, setMas] = useState(false);
  const botonMas = useRef<HTMLButtonElement>(null);
  const { pathname } = useLocation();
  const Icono = ICONO_TEMA[tema];

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' });
  }, [pathname]);

  useEffect(() => {
    if (!mas) return;
    const tecla = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      setMas(false);
      botonMas.current?.focus();
    };
    document.addEventListener('keydown', tecla);
    return () => document.removeEventListener('keydown', tecla);
  }, [mas]);

  const seccion = pathname.startsWith('/cuenta')
    ? ({ ruta: 'cuenta', nombre: 'Mi cuenta' } as const)
    : (PESTANAS.find((p) => pathname.startsWith(`/${p.ruta}`)) ?? PESTANAS[0]);
  const objetivo = vistas.data?.views?.planPestana.media;
  const contradicciones = vistas.data?.views?.coherencia ?? [];
  const fallo = (estado.error ?? vistas.error) && (estado.data || vistas.data);
  // Spec 0106: cuenta sin Garmin conectado; en vez de las pestañas con errores, un aviso
  const sinGarmin = !estado.data && estado.error instanceof ApiError && estado.error.clase === 'sin_garmin';
  const subtitulo =
    seccion.ruta === 'hoy' ? fechaLarga() : objetivo ? `Media de Madrid · ${fD(objetivo.fecha)}` : 'Media de Madrid';
  const sinc = vistas.data?.views?.salud.sincronizacion;
  const secundarias = PESTANAS.filter((p) => !(RUTAS_BARRA_MOVIL as readonly string[]).includes(p.ruta));
  const enMas = secundarias.some((p) => pathname.startsWith(`/${p.ruta}`));

  return (
    <div className="lg:grid lg:grid-cols-[236px_minmax(0,1fr)]">
      <a href="#contenido" className="bg-acento text-sobre-acento sr-only z-50 p-2 focus:not-sr-only focus:fixed">
        Saltar al contenido
      </a>
      <aside className="border-borde bg-fondo2 sticky top-0 hidden h-screen flex-col gap-6 border-r px-3.5 py-5 lg:flex">
        <Marca />
        <nav id="secciones" aria-label="Secciones">
          <ul className="flex flex-col gap-1">
            {PESTANAS.map((p) => {
              const I = ICONO_SECCION[p.ruta];
              return (
                <li key={p.ruta}>
                  <NavLink to={`/${p.ruta}`} className={enlace}>
                    {I && <I className="size-5 shrink-0" aria-hidden="true" />}
                    {p.nombre}
                  </NavLink>
                </li>
              );
            })}
          </ul>
        </nav>
        {conSesion && (
          <button
            type="button"
            onClick={() => void salir()}
            className="text-suave hover:text-texto mt-auto flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium"
          >
            <LogOut className="size-5 shrink-0" aria-hidden="true" />
            Cerrar sesión
          </button>
        )}
        <ul className={cn('text-suave flex flex-col gap-1.5 text-xs', !conSesion && 'mt-auto')} aria-label="Estado">
          <li className="flex items-center gap-2">
            <span
              className={sinGarmin ? 'bg-neutral size-2 rounded-full' : 'bg-ok size-2 rounded-full'}
              aria-hidden="true"
            />
            {sinGarmin ? 'Garmin: sin conectar' : 'Backend: conectado'}
          </li>
          {estado.data && <li>Actualizado {fFechaHora(estado.data.generated_at)}</li>}
        </ul>
      </aside>

      <div className="min-w-0">
        <header className="bg-fondo border-borde sticky top-0 z-20 flex items-center gap-3 border-b px-4 py-3 lg:px-7">
          <div className="mr-auto min-w-0">
            <h1 className="truncate text-xl leading-tight font-bold lg:text-2xl">
              {seccion.nombre}
              {seccion.ruta === 'hoy' && (
                <span className="text-suave hidden font-medium sm:inline"> · {subtitulo}</span>
              )}
            </h1>
            <p className="text-suave truncate text-xs sm:text-sm">
              {seccion.ruta === 'hoy' ? <span className="sm:hidden">{subtitulo}</span> : subtitulo}
            </p>
          </div>
          {sinc && (
            <p className="text-suave hidden items-center gap-1.5 text-sm xl:flex">
              <CircleCheck className="text-ok size-4" aria-hidden="true" />
              {sinc.texto}
            </p>
          )}
          {estado.data?.capabilities.sincronizar === true && <SyncButton />}
          <button
            type="button"
            onClick={cambiar}
            className="border-borde bg-tarjeta shadow-tarjeta rounded-[10px] border p-2.5"
            aria-label={`Cambiar tema (ahora ${NOMBRE_TEMA[tema]})`}
            title={`Tema: ${NOMBRE_TEMA[tema]}`}
          >
            <Icono className="size-4" aria-hidden="true" />
          </button>
          {conSesion && (
            <NavLink
              to="/cuenta"
              className="border-borde bg-tarjeta rounded-[10px] border px-3 py-2 text-sm whitespace-nowrap"
            >
              Mi cuenta
            </NavLink>
          )}
          {conSesion && (
            <button
              type="button"
              onClick={() => void salir()}
              aria-label="Cerrar sesión"
              title="Cerrar sesión"
              className="border-borde bg-tarjeta shadow-tarjeta flex items-center gap-1.5 rounded-[10px] border px-3 py-2 text-sm whitespace-nowrap"
            >
              <LogOut className="size-4" aria-hidden="true" />
              <span className="hidden sm:inline">Cerrar sesión</span>
            </button>
          )}
        </header>
        <main id="contenido" tabIndex={-1} className="mx-auto max-w-[1480px] px-4 pb-28 lg:px-7 lg:pb-10">
          {estado.data?.capabilities.reiniciar === true && (
            <p role="status" className="border-warn bg-tarjeta mt-3 rounded-lg border px-3 py-2">
              {conSesion
                ? 'Hay una versión nueva del panel: recarga la página.'
                : 'El programa del dashboard se ha actualizado: cierra su ventana y vuelve a abrir «abrir_dashboard.py».'}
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
                El plan tiene {contradicciones.length}{' '}
                {contradicciones.length > 1 ? 'contradicciones' : 'contradicción'}
              </summary>
              <ul className="list-disc pl-5">
                {contradicciones.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
            </details>
          )}
          {sinGarmin ? <SinGarmin /> : <Outlet />}
          {estado.data && (
            <footer className="text-suave mt-6 text-center text-xs">
              Datos de Garmin Connect · {estado.data.actividades} actividades
              {' · '}
              <button
                type="button"
                className="text-acento px-1 py-2 underline"
                onClick={() => {
                  void estado.refetch();
                  void vistas.refetch();
                }}
              >
                Volver a leer
              </button>
            </footer>
          )}
        </main>
      </div>

      {mas && (
        <div className="fixed inset-x-0 bottom-[68px] z-30 px-3 lg:hidden">
          <ul
            id="mas-secciones"
            className="bg-tarjeta border-borde shadow-tarjeta grid grid-cols-3 gap-1 rounded-2xl border p-2"
          >
            {secundarias.map((p) => {
              const I = ICONO_SECCION[p.ruta];
              return (
                <li key={p.ruta}>
                  <NavLink
                    to={`/${p.ruta}`}
                    onClick={() => setMas(false)}
                    className={cn(enlace({ isActive: pathname.startsWith(`/${p.ruta}`) }), 'flex-col gap-1 text-xs')}
                  >
                    {I && <I className="size-5" aria-hidden="true" />}
                    {p.nombre}
                  </NavLink>
                </li>
              );
            })}
            {conSesion && (
              <li>
                <button
                  type="button"
                  onClick={() => {
                    setMas(false);
                    void salir();
                  }}
                  className={cn(enlace({ isActive: false }), 'w-full flex-col gap-1 text-xs')}
                >
                  <LogOut className="size-5" aria-hidden="true" />
                  Cerrar sesión
                </button>
              </li>
            )}
          </ul>
        </div>
      )}
      <nav
        aria-label="Navegación móvil"
        className="bg-fondo border-borde fixed inset-x-0 bottom-0 z-30 border-t lg:hidden"
      >
        <ul className="mx-auto grid max-w-xl grid-cols-5 px-1 pt-1 pb-[max(0.25rem,env(safe-area-inset-bottom))]">
          {RUTAS_BARRA_MOVIL.map((r) => {
            const p = PESTANAS.find((x) => x.ruta === r);
            const I = ICONO_SECCION[r];
            if (!p) return null;
            return (
              <li key={r}>
                <NavLink
                  to={`/${r}`}
                  onClick={() => setMas(false)}
                  className={({ isActive }) =>
                    cn(
                      'flex min-h-14 flex-col items-center justify-center gap-0.5 rounded-xl text-[11px] font-medium',
                      isActive ? 'text-acento' : 'text-suave',
                    )
                  }
                >
                  {I && <I className="size-5" aria-hidden="true" />}
                  {p.nombre}
                </NavLink>
              </li>
            );
          })}
          <li>
            <button
              ref={botonMas}
              type="button"
              onClick={() => setMas((v) => !v)}
              aria-expanded={mas}
              aria-controls="mas-secciones"
              aria-label={mas ? 'Cerrar el menú' : 'Abrir el menú'}
              className={cn(
                'flex min-h-14 w-full flex-col items-center justify-center gap-0.5 rounded-xl text-[11px] font-medium',
                mas || enMas ? 'text-acento' : 'text-suave',
              )}
            >
              {mas ? <X className="size-5" aria-hidden="true" /> : <Ellipsis className="size-5" aria-hidden="true" />}
              Más
            </button>
          </li>
        </ul>
      </nav>
      <Fichas />
    </div>
  );
}
