import { useEffect, useRef } from 'react';
import type { Opciones } from './echarts';
import { color, useVersionTema } from './useVersionTema';

type Grafica = { setOption(o: unknown, o2?: unknown): void; resize(): void; dispose(): void };

// notMerge: no quedan restos de las opciones anteriores; la instancia (y su DOM) se reutiliza
const pintar = (grafica: Grafica, opciones: () => Opciones) =>
  grafica.setOption(
    {
      animation: false, // en un móvil modesto, animar duplica lo que tarda en cambiar de pestaña
      textStyle: { color: color('var(--mut)'), fontFamily: 'inherit' },
      ...(opciones() as object),
    },
    { notMerge: true },
  );

export function EChart({
  opciones,
  alto = 200,
  etiqueta,
}: {
  opciones: () => Opciones;
  alto?: number;
  etiqueta: string;
}) {
  const caja = useRef<HTMLDivElement>(null);
  const grafica = useRef<Grafica | null>(null);
  const ultimas = useRef(opciones);
  const tema = useVersionTema();

  // Una sola instancia por montaje: crearla es lo caro (spec 0096, P22)
  useEffect(() => {
    const nodo = caja.current;
    // En un entorno sin tamaño (pruebas) no se dibuja: queda la tabla alternativa
    if (!nodo || !nodo.clientWidth) return;
    let desmontada = false;
    let liberar: (() => void) | undefined;
    // ECharts es lo que más pesa: la web conectada lo carga con la primera gráfica. Sin conexión va dentro del HTML.
    void import('./echarts').then(({ echarts }) => {
      if (desmontada) return;
      const nueva = echarts.init(nodo, undefined, { renderer: 'svg' });
      grafica.current = nueva;
      pintar(nueva, ultimas.current);
      const observador = new ResizeObserver(() => nueva.resize());
      observador.observe(nodo);
      liberar = () => {
        observador.disconnect();
        nueva.dispose();
        grafica.current = null;
      };
    });
    return () => {
      desmontada = true;
      liberar?.();
    };
  }, []);

  // Cambian los datos o el tema: se repinta la misma gráfica
  useEffect(() => {
    ultimas.current = opciones;
    if (grafica.current) pintar(grafica.current, opciones);
  }, [opciones, tema]);

  return <div ref={caja} role="img" aria-label={etiqueta} style={{ height: alto, width: '100%' }} />;
}
