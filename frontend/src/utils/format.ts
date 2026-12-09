// Presentación de números y fechas en español (decimales con coma). Solo formato: ningún cálculo deportivo.
type N = number | null | undefined;
const dos = (n: number) => String(n).padStart(2, '0');

export const fR = (v: N) => (v == null ? '–' : String(v).replace('.', ','));
export const fN = (v: N, d = 1) =>
  v == null || Number.isNaN(v)
    ? '–'
    : v.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: false });
export const fMiles = (v: N) => (v == null ? '–' : Math.round(v).toLocaleString('es-ES'));

export function fT(segundos: N) {
  if (segundos == null) return '–';
  const s = Math.round(segundos);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  return h ? `${h}h ${dos(m)}m` : `${m}:${dos(s % 60)}`;
}

/** Ritmo por km a partir de la velocidad en m/s. */
export function fP(velocidad: N) {
  if (velocidad == null || !(velocidad > 0.3)) return '–';
  const m = 1000 / velocidad / 60;
  return `${Math.floor(m)}:${dos(Math.round((m % 1) * 60) % 60)}`;
}

export const fH = (h: N) => (h == null ? '–' : `${Math.floor(h)} h ${dos(Math.round((h % 1) * 60) % 60)}`);

const fecha = (s: string) => new Date(s.length > 10 ? s.replace(' ', 'T') : `${s}T00:00`);

export const fD = (s: string) => fecha(s).toLocaleDateString('es', { day: 'numeric', month: 'short', year: '2-digit' });
export const fDia = (s: string) =>
  fecha(s).toLocaleDateString('es', { weekday: 'short', day: 'numeric', month: 'short' });
export const fDiaCorto = (s: string) => fecha(s).toLocaleDateString('es', { day: 'numeric', month: 'short' });
export const fDiaLargo = (s: string) => {
  const t = fecha(s).toLocaleDateString('es', { weekday: 'long', day: 'numeric', month: 'long' });
  return t.charAt(0).toUpperCase() + t.slice(1);
};
export const fFechaHora = (s: string) =>
  new Date(s).toLocaleString('es', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });

/** Minutos decimales como «m:ss» (ritmos de las series). */
export function fMinutos(minutos: N) {
  if (minutos == null) return '–';
  const s = Math.round(minutos * 60);
  return `${Math.floor(s / 60)}:${dos(s % 60)}`;
}
