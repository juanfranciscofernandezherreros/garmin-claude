import { useEffect, useRef, useState, type ReactNode } from 'react';

/** Monta su contenido cuando se acerca a la pantalla: la gráfica no se descarga ni se dibuja hasta entonces. */
export function AlEntrarEnPantalla({ alto, children }: { alto: number; children: ReactNode }) {
  const caja = useRef<HTMLDivElement>(null);
  const [visto, setVisto] = useState(() => typeof IntersectionObserver === 'undefined');
  useEffect(() => {
    const el = caja.current;
    if (visto || !el) return;
    const obs = new IntersectionObserver(
      (e) => {
        if (e.some((x) => x.isIntersecting)) setVisto(true);
      },
      { rootMargin: '200px' },
    );
    obs.observe(el);
    return () => obs.disconnect();
  }, [visto]);
  return (
    <div ref={caja} style={visto ? undefined : { minHeight: alto }}>
      {visto ? children : null}
    </div>
  );
}
