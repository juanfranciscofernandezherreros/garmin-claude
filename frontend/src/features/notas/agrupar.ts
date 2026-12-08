// La misma regla que ui/notas.js y NotasPantalla.kt: de hoy en adelante primero (el más próximo arriba) y después los
// pasados (el más reciente arriba). Dentro de un día, en orden de creación.
import type { Nota } from '@/api/types';

export function agruparNotas(notas: Nota[], hoy: string) {
  const porDia = new Map<string, Nota[]>();
  for (const n of notas) porDia.set(n.fecha, [...(porDia.get(n.fecha) ?? []), n]);
  const claves = [...porDia.keys()];
  const proximos = claves.filter((k) => k >= hoy).sort();
  const pasados = claves
    .filter((k) => k < hoy)
    .sort()
    .reverse();
  return [...proximos, ...pasados].map((fecha) => ({
    fecha,
    hoy: fecha === hoy,
    futuro: fecha > hoy,
    notas: (porDia.get(fecha) ?? []).sort((a, b) => a.id - b.id),
  }));
}
