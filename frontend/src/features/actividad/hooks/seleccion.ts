// Qué se puede marcar para comparar (máximo dos, mismo deporte). Las cifras de la comparación las calcula el backend.
import type { Esquemas } from '@/api/types';

type Fila = Esquemas['FilaLista'];
type Nombrar = (tipo: string | null) => string;

export function marcar(sel: Fila[], a: Fila, nombre: Nombrar): { sel: Fila[]; aviso: string | null } {
  if (sel.some((x) => x.id === a.id)) return { sel: sel.filter((x) => x.id !== a.id), aviso: null };
  const primera = sel[0];
  if (primera && primera.tipo !== a.tipo) {
    return {
      sel,
      aviso: `No son comparables: ${nombre(primera.tipo)} y ${nombre(a.tipo)}. Elige otra actividad de ${nombre(primera.tipo).toLowerCase()}.`,
    };
  }
  if (sel.length >= 2) return { sel, aviso: 'Ya hay dos marcadas: desmarca una para cambiarla.' };
  return { sel: [...sel, a], aviso: null };
}

export function avisoLista(lista: Fila[], sel: Fila[], nombre: Nombrar): string | null {
  if (!lista.length) return 'No hay actividades para comparar con estos filtros.';
  const primera = sel[0];
  if (sel.length === 1 && primera && lista.filter((a) => a.tipo === primera.tipo).length < 2) {
    return `Solo hay una actividad de ${nombre(primera.tipo).toLowerCase()} con estos filtros: hacen falta al menos dos del mismo deporte.`;
  }
  const cuenta = new Map<string | null, number>();
  for (const a of lista) cuenta.set(a.tipo, (cuenta.get(a.tipo) ?? 0) + 1);
  if (![...cuenta.values()].some((n) => n >= 2))
    return 'Hacen falta al menos dos actividades del mismo deporte para comparar.';
  return null;
}
