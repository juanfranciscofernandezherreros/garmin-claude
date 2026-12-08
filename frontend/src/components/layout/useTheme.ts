import { useEffect, useState } from 'react';

const SECUENCIA = ['', 'light', 'dark'] as const;
type Tema = (typeof SECUENCIA)[number];
export const NOMBRE_TEMA: Record<Tema, string> = { '': 'automático', light: 'claro', dark: 'oscuro' };

function leido(): Tema {
  try {
    const t = localStorage.getItem('theme');
    return SECUENCIA.find((s) => s === t) ?? '';
  } catch {
    return '';
  }
}

/** Automático, claro u oscuro; la preferencia se queda en este navegador. */
export function useTheme() {
  const [tema, setTema] = useState<Tema>(leido);
  useEffect(() => {
    if (tema) document.documentElement.dataset.theme = tema;
    else delete document.documentElement.dataset.theme;
    try {
      localStorage.setItem('theme', tema);
    } catch {
      /* sin almacenamiento, el tema dura lo que la pestaña */
    }
  }, [tema]);
  return {
    tema,
    cambiar: () => setTema((t) => SECUENCIA[(SECUENCIA.indexOf(t) + 1) % SECUENCIA.length] ?? ''),
  };
}
