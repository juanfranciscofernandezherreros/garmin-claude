// Cómo se enseñan y se corrigen los pasos de una sesión. Solo formato y lectura de campos: valida el servidor.
import type { Paso, PasoSesion } from './api';

export const NOMBRE_PASO = {
  warmup: 'Calentamiento',
  interval: 'Intervalo',
  recovery: 'Recuperación',
  cooldown: 'Vuelta a la calma',
} as const;
export const NOMBRE_FIN = {
  time: 'Tiempo (segundos)',
  distance: 'Distancia (metros)',
  'lap.button': 'Botón de vuelta',
};

const coma = (n: number) => String(n).replace('.', ',');
export const ritmoTexto = (segundos: number) =>
  `${Math.floor(segundos / 60)}:${String(segundos % 60).padStart(2, '0')}`;

function cantidad(paso: Paso) {
  if (paso.fin === 'lap.button' || paso.valor == null) return 'hasta pulsar vuelta';
  if (paso.fin === 'distance') return paso.valor >= 1000 ? `${coma(paso.valor / 1000)} km` : `${coma(paso.valor)} m`;
  const minutos = Math.floor(paso.valor / 60);
  const resto = Math.round(paso.valor % 60);
  if (!minutos) return `${resto} s`;
  return resto ? `${minutos} min ${resto} s` : `${minutos} min`;
}

export function textoPaso(paso: PasoSesion): string {
  if (paso.tipo === 'repeat') return `${paso.repeticiones} × (${paso.pasos.map(textoPaso).join(', ')})`;
  const { ritmo } = paso;
  let objetivo = '';
  if (ritmo) {
    const rango = ritmo.lento === ritmo.rapido ? [ritmo.rapido] : [ritmo.rapido, ritmo.lento];
    objetivo = ` a ${rango.map(ritmoTexto).join('–')} /km`;
  }
  return `${NOMBRE_PASO[paso.tipo]} · ${cantidad(paso)}${objetivo}`;
}

/** Un paso mientras se escribe: los números son texto hasta que se confirma. */
export type Borrador = {
  id: number;
  tipo: Paso['tipo'] | 'repeat';
  fin: Paso['fin'];
  valor: string;
  rapido: string;
  lento: string;
  repeticiones: string;
  pasos: Borrador[];
};

let siguiente = 0;
export const nuevoPaso = (tipo: Borrador['tipo'] = 'interval'): Borrador => ({
  id: ++siguiente,
  tipo,
  fin: 'time',
  valor: '',
  rapido: '',
  lento: '',
  repeticiones: tipo === 'repeat' ? '2' : '',
  pasos: tipo === 'repeat' ? [nuevoPaso(), nuevoPaso('recovery')] : [],
});

export function aBorrador(paso: PasoSesion): Borrador {
  if (paso.tipo === 'repeat') {
    return {
      ...nuevoPaso(),
      tipo: 'repeat',
      repeticiones: String(paso.repeticiones),
      pasos: paso.pasos.map(aBorrador),
    };
  }
  return {
    ...nuevoPaso(paso.tipo),
    fin: paso.fin,
    valor: paso.valor == null ? '' : coma(paso.valor),
    rapido: paso.ritmo ? ritmoTexto(paso.ritmo.rapido) : '',
    lento: paso.ritmo ? ritmoTexto(paso.ritmo.lento) : '',
  };
}

function segundosDeRitmo(texto: string): number | null {
  const m = /^(\d{1,2}):([0-5]\d)$/.exec(texto.trim());
  return m ? Number(m[1]) * 60 + Number(m[2]) : null;
}

function aEjecutable(b: Borrador): Paso | string {
  const tipo = b.tipo as Paso['tipo'];
  let valor: number | null = null;
  if (b.fin !== 'lap.button') {
    valor = Number(b.valor.trim().replace(',', '.'));
    if (!(valor > 0)) return `Falta la cantidad de «${NOMBRE_PASO[tipo]}».`;
  }
  if (!b.rapido.trim() && !b.lento.trim()) return { tipo, fin: b.fin, valor, ritmo: null };
  const rapido = segundosDeRitmo(b.rapido || b.lento);
  const lento = segundosDeRitmo(b.lento || b.rapido);
  if (rapido == null || lento == null || rapido > lento) {
    return 'El ritmo se escribe como minutos:segundos, y el rápido no puede ser mayor que el lento.';
  }
  return { tipo, fin: b.fin, valor, ritmo: { lento, rapido } };
}

/** Los pasos listos para enviar, o el primer problema que se ve. */
export function aPasos(borradores: Borrador[]): PasoSesion[] | string {
  if (!borradores.length) return 'Añade al menos un paso.';
  const pasos: PasoSesion[] = [];
  for (const b of borradores) {
    if (b.tipo !== 'repeat') {
      const paso = aEjecutable(b);
      if (typeof paso === 'string') return paso;
      pasos.push(paso);
      continue;
    }
    const repeticiones = Number(b.repeticiones);
    if (!Number.isInteger(repeticiones) || repeticiones < 2 || repeticiones > 99) {
      return 'Las series se repiten entre 2 y 99 veces.';
    }
    if (!b.pasos.length) return 'Cada bloque de series necesita al menos un paso.';
    const dentro: Paso[] = [];
    for (const hijo of b.pasos) {
      const paso = aEjecutable(hijo);
      if (typeof paso === 'string') return paso;
      dentro.push(paso);
    }
    pasos.push({ tipo: 'repeat', repeticiones, pasos: dentro });
  }
  return pasos;
}
