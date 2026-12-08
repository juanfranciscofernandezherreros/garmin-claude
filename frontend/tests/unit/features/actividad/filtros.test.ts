// El orden de cada combinación lo manda el backend; la web solo elige y busca.
import { describe, expect, it } from 'vitest';
import { combinacion, FILTROS_INICIALES, listaFiltrada, nombreTipo } from '@/features/actividad/hooks/filtros';
import { fixtures } from '@/test/render';

const v = fixtures().vistas.views;
const ids = (f: Partial<typeof FILTROS_INICIALES>) => listaFiltrada(v, { ...FILTROS_INICIALES, ...f }).map((a) => a.id);

describe('filtros de actividad', () => {
  it.each(['date', 'dist', 'dur', 'cal'] as const)('respeta el orden «%s» recibido', (orden) => {
    expect(ids({ orden })).toEqual(combinacion(v, { ...FILTROS_INICIALES, orden }).combo?.orden[orden]);
  });

  it('filtra por tipo y por periodo con las combinaciones recibidas', () => {
    const periodo = v.actividad.periodos.find((p) => p.dias === 0);
    for (const { tipo, n } of periodo?.tipos ?? []) {
      expect(ids({ tipo })).toHaveLength(n);
      expect(listaFiltrada(v, { ...FILTROS_INICIALES, tipo }).every((a) => a.tipo === tipo)).toBe(true);
    }
    expect(ids({ dias: 30 }).length).toBeLessThanOrEqual(ids({ dias: 0 }).length);
  });

  it('busca sin distinguir mayúsculas y no encuentra lo que no está', () => {
    const nombre = v.actividad.lista[0]?.nombre ?? '';
    expect(ids({ busqueda: nombre.toUpperCase() }).length).toBeGreaterThan(0);
    expect(ids({ busqueda: 'no existe ninguna así' })).toEqual([]);
  });

  it('un tipo desconocido tiene nombre legible', () => {
    expect(nombreTipo(v, 'tipo_raro').nombre).toBe('tipo raro');
    expect(nombreTipo(v, null).nombre).toBe('Actividad');
  });
});
