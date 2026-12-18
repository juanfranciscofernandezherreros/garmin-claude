// Monta la aplicación entera con una fuente falsa hecha con los fixtures inventados.
import { render } from '@testing-library/react';
import { vi } from 'vitest';
import { App } from '@/app/App';
import type { Comida, Estado, FichaRespuesta, Nota, VistasConDatos } from '@/api/types';
import type { Fuente } from '@/data/source';
import completoEstado from '../../tests/fixtures/completo/estado.json';
import completoVistas from '../../tests/fixtures/completo/vistas.json';
import minimoEstado from '../../tests/fixtures/minimo/estado.json';
import minimoVistas from '../../tests/fixtures/minimo/vistas.json';
import completoFichas from '../../tests/fixtures/completo/fichas.json';
import minimoFichas from '../../tests/fixtures/minimo/fichas.json';

const copia = <T,>(x: unknown) => structuredClone(x) as T;

export function fixtures(caso: 'completo' | 'minimo' = 'completo') {
  const completo = caso === 'completo';
  return {
    estado: copia<Estado>((completo ? completoEstado : minimoEstado).cuerpo),
    vistas: copia<VistasConDatos>((completo ? completoVistas : minimoVistas).cuerpo),
    fichas: copia<Record<string, FichaRespuesta>>((completo ? completoFichas : minimoFichas).cuerpo.fichas),
  };
}

export function fuenteFalsa(cambios: Partial<Fuente> = {}, caso: 'completo' | 'minimo' = 'completo'): Fuente {
  const f = fixtures(caso);
  const apuntes = <T,>() => ({
    listar: vi.fn(() => Promise.resolve([] as T[])),
    crear: vi.fn(() => Promise.resolve({})),
    editar: vi.fn(() => Promise.resolve({})),
    borrar: vi.fn(() => Promise.resolve({})),
  });
  return {
    estado: vi.fn(() => Promise.resolve(f.estado)),
    vistas: vi.fn(() => Promise.resolve(f.vistas)),
    ficha: vi.fn((id: number) => {
      const ficha = f.fichas[String(id)];
      return ficha ? Promise.resolve(ficha) : Promise.reject(new Error('sin ficha'));
    }),
    comparar: vi.fn(() => Promise.reject(new Error('sin comparación en esta prueba'))),
    sincronizar: vi.fn(() => Promise.reject(new Error('sin sincronización en esta prueba'))),
    notas: apuntes<Nota>(),
    comidas: apuntes<Comida>(),
    recalculo: {
      proponer: vi.fn(() => Promise.reject(new Error('sin recálculo en esta prueba'))),
      aplicar: vi.fn(() => Promise.reject(new Error('sin recálculo en esta prueba'))),
    },
    cuenta: vi.fn(() => Promise.reject(new Error('sin cuenta en esta prueba'))),
    gestion: {
      cambiar: vi.fn(() => Promise.reject(new Error('sin cuenta en esta prueba'))),
      privacidad: vi.fn(() => Promise.reject(new Error('sin cuenta en esta prueba'))),
      exportar: vi.fn(() => Promise.reject(new Error('sin cuenta en esta prueba'))),
      eliminar: vi.fn(() => Promise.reject(new Error('sin cuenta en esta prueba'))),
      comprobarGarmin: vi.fn(() => Promise.reject(new Error('sin Garmin en esta prueba'))),
    },
    borrador: {
      leer: vi.fn(() => Promise.resolve(null)),
      poner: vi.fn(() => Promise.reject(new Error('sin borrador en esta prueba'))),
      quitar: vi.fn(() => Promise.reject(new Error('sin borrador en esta prueba'))),
      borrar: vi.fn(() => Promise.reject(new Error('sin borrador en esta prueba'))),
      publicar: vi.fn(() => Promise.reject(new Error('sin borrador en esta prueba'))),
    },
    seguimiento: {
      listar: vi.fn(() => Promise.resolve([])),
      guardar: vi.fn(() => Promise.resolve()),
      borrar: vi.fn(() => Promise.resolve()),
    },
    ...cambios,
  };
}

export function abrir(ruta: string, fuente: Fuente = fuenteFalsa()) {
  window.location.hash = `#${ruta}`;
  return { fuente, ...render(<App fuente={fuente} />) };
}
