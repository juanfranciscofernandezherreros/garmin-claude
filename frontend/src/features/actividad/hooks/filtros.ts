// Filtros y orden de la lista. El orden de cada combinación viene calculado del backend.
import type { Esquemas, ConActividad } from '@/api/types';

export type Orden = keyof Esquemas['Orden'];
export type Filtros = { dias: number; tipo: string; orden: Orden; busqueda: string };

export const FILTROS_INICIALES: Filtros = { dias: 0, tipo: 'all', orden: 'date', busqueda: '' };

export function combinacion(v: ConActividad, f: Filtros) {
  const periodo = v.actividad.periodos.find((p) => p.dias === f.dias) ?? v.actividad.periodos[0];
  const combo = periodo?.combos[f.tipo] ?? periodo?.combos.all;
  return { periodo, combo };
}

export function nombreTipo(v: ConActividad, tipo: string | null) {
  if (!tipo) return { nombre: 'Actividad', icono: '⏱️', color: '#64748b' };
  return v.actividad.tipos[tipo] ?? { nombre: tipo.replaceAll('_', ' '), icono: '⏱️', color: '#64748b' };
}

export function listaFiltrada(v: ConActividad, f: Filtros) {
  const porId = new Map(v.actividad.lista.map((a) => [a.id, a]));
  const ids = combinacion(v, f).combo?.orden[f.orden] ?? [];
  const todas = ids.map((id) => porId.get(id)).filter((a) => a !== undefined);
  const q = f.busqueda.trim().toLowerCase();
  if (!q) return todas;
  return todas.filter((a) => `${a.nombre}${nombreTipo(v, a.tipo).nombre}${a.lugar}`.toLowerCase().includes(q));
}
