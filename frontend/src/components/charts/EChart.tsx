import { useEffect, useRef } from 'react';
import type { Opciones } from './echarts';
import { color, useVersionTema } from './useVersionTema';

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
  const tema = useVersionTema();

  useEffect(() => {
    const nodo = caja.current;
    // En un entorno sin tamaño (pruebas) no se dibuja: queda la tabla alternativa
    if (!nodo || !nodo.clientWidth) return;
    let desmontada = false;
    let liberar: (() => void) | undefined;
    // ECharts es lo que más pesa: la web conectada lo carga con la primera gráfica. Sin conexión va dentro del HTML.
    void import('./echarts').then(({ echarts }) => {
      if (desmontada) return;
      const grafica = echarts.init(nodo, undefined, { renderer: 'svg' });
      grafica.setOption({
        animation: false, // en un móvil modesto, animar duplica lo que tarda en cambiar de pestaña
        textStyle: { color: color('var(--mut)'), fontFamily: 'inherit' },
        ...(opciones() as object),
      });
      const observador = new ResizeObserver(() => grafica.resize());
      observador.observe(nodo);
      liberar = () => {
        observador.disconnect();
        grafica.dispose();
      };
    });
    return () => {
      desmontada = true;
      liberar?.();
    };
  }, [opciones, tema]);

  return <div ref={caja} role="img" aria-label={etiqueta} style={{ height: alto, width: '100%' }} />;
}
