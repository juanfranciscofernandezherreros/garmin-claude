// Reglas del seguimiento (spec 0102): semáforo, ritmos de carrera y CSV. Todo a la vista, sin diagnósticos.
import type { Registro, RegistroDatos } from '@/api/types';

export type Color = 'verde' | 'amarillo' | 'rojo';

export function semaforo(d: RegistroDatos): { color: Color; motivos: string[] } {
  const rojo: string[] = [];
  const amarillo: string[] = [];
  if ((d.dolor ?? 0) >= 5) rojo.push('dolor de 5 o más');
  else if ((d.dolor ?? 0) >= 3) amarillo.push('dolor de 3 a 4');
  if (d.enfermo) rojo.push('estás enfermo');
  if (d.sueno != null && d.sueno < 6) amarillo.push('menos de 6 horas de sueño');
  if ((d.fatiga ?? 0) >= 7) amarillo.push('fatiga alta');
  if (d.energia != null && d.energia <= 3) amarillo.push('poca energía');
  if ((d.estres ?? 0) >= 8) amarillo.push('mucho estrés');
  if (rojo.length) return { color: 'rojo', motivos: [...rojo, ...amarillo] };
  return { color: amarillo.length ? 'amarillo' : 'verde', motivos: amarillo };
}

export const CONSEJO: Record<Color, string> = {
  verde: 'Sigue con el plan.',
  amarillo: 'Pasa la calidad a suave, quita un 20–30 % de km y no hagas fuerza de piernas.',
  rojo: 'Para. Si el dolor no se va, hay fiebre, mareo o molestias en el pecho, consulta a un profesional sanitario.',
};

const MEDIA = 21.0975;
/** Segundos por km de más o de menos respecto a la media, por tramo del recorrido (perfil aproximado). */
const TRAMOS: ReadonlyArray<readonly [number, number]> = [
  [3, 16],
  [5, -1],
  [14, -3],
  [16, 9],
  [MEDIA, -1],
];

/** Tiempo de paso (s) en el km `km` para acabar la media en `total` segundos. */
export function paso(total: number, km: number): number {
  const extra = (hasta: number) => {
    let antes = 0;
    let suma = 0;
    for (const [fin, delta] of TRAMOS) {
      suma += Math.max(0, Math.min(hasta, fin) - antes) * delta;
      antes = fin;
    }
    return suma;
  };
  return km * (total / MEDIA) + extra(km) - (km / MEDIA) * extra(MEDIA);
}

export function reloj(segundos: number): string {
  const s = Math.round(segundos);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const dos = (n: number) => String(n).padStart(2, '0');
  return h ? `${h}:${dos(m)}:${dos(s % 60)}` : `${m}:${dos(s % 60)}`;
}

/** «2:10» o «2:09:59» en segundos; null si no se entiende. */
export function leerTiempo(texto: string): number | null {
  const m = /^(\d):([0-5]\d)(?::([0-5]\d))?$/.exec(texto.trim());
  return m ? Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3] ?? 0) : null;
}

const NUMEROS = [
  'km',
  'minutos',
  'fc_media',
  'fc_max',
  'desnivel',
  'rpe',
  'sueno',
  'fatiga',
  'dolor',
  'energia',
  'estres',
  'geles',
] as const;
const COLUMNAS = ['fecha', 'estado', ...NUMEROS, 'enfermo', 'donde', 'comentarios', 'ejercicios'] as const;

export function aCsv(registros: Registro[]): string {
  const celda = (v: unknown) => `"${String(v ?? '').replaceAll('"', '""')}"`;
  const filas = registros.map((r) =>
    COLUMNAS.map((c) => {
      if (c === 'fecha') return celda(r.fecha);
      if (c === 'ejercicios') return celda(JSON.stringify(r.datos.ejercicios ?? []));
      return celda(r.datos[c]);
    }).join(';'),
  );
  return [COLUMNAS.join(';'), ...filas].join('\r\n');
}

function partir(texto: string): string[][] {
  const filas: string[][] = [[]];
  let celda = '';
  let comillas = false;
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i];
    if (comillas) {
      if (c !== '"') celda += c;
      else if (texto[i + 1] === '"') celda += texto[++i];
      else comillas = false;
    } else if (c === '"') comillas = true;
    else if (c === ';' || c === '\n') {
      filas[filas.length - 1]?.push(celda);
      celda = '';
      if (c === '\n') filas.push([]);
    } else if (c !== '\r') celda += c;
  }
  filas[filas.length - 1]?.push(celda);
  return filas.filter((f) => f.some((x) => x !== ''));
}

/** Lee un CSV exportado desde aquí. Lanza un error con la fila que no se entiende. */
export function deCsv(texto: string): Registro[] {
  const [cabecera, ...filas] = partir(texto.replace(/^\uFEFF/, ''));
  if (!cabecera?.includes('fecha')) throw new Error('El fichero no es un registro exportado desde aquí.');
  return filas.map((f, n) => {
    const v = (c: string) => f[cabecera.indexOf(c)] ?? '';
    const fecha = v('fecha');
    if (!/^\d{4}-\d{2}-\d{2}$/.test(fecha)) throw new Error(`Fila ${n + 2}: falta la fecha.`);
    const datos: RegistroDatos = {
      estado: (v('estado') || 'pendiente') as RegistroDatos['estado'],
      enfermo: v('enfermo') === 'true',
      donde: v('donde'),
      comentarios: v('comentarios'),
      ejercicios: JSON.parse(v('ejercicios') || '[]') as RegistroDatos['ejercicios'],
    };
    for (const c of NUMEROS) if (v(c) !== '') datos[c] = Number(v(c));
    return { fecha, datos };
  });
}
