import { useEffect, useState } from 'react';

/** Cambia cuando cambia el tema (elegido o del sistema), para repintar con sus colores. */
export function useVersionTema() {
  const [version, setVersion] = useState(0);
  useEffect(() => {
    const subir = () => setVersion((v) => v + 1);
    const observador = new MutationObserver(subir);
    observador.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    const sistema = window.matchMedia?.('(prefers-color-scheme: dark)');
    sistema?.addEventListener('change', subir);
    return () => {
      observador.disconnect();
      sistema?.removeEventListener('change', subir);
    };
  }, []);
  return version;
}

/** El color real de una variable CSS: ECharts no entiende var(--…). */
export function color(valor: string): string {
  const m = /^var\((--[\w-]+)\)$/.exec(valor);
  if (!m?.[1]) return valor;
  return getComputedStyle(document.documentElement).getPropertyValue(m[1]).trim() || valor;
}
