// Monta la aplicación entera con una fuente falsa hecha con los fixtures inventados.
import { render } from '@testing-library/react';
import { vi } from 'vitest';
import { App } from '@/app/App';
import type { Comida, Dashboard, Nota, VistasRespuesta } from '@/api/types';
import type { Fuente } from '@/data/source';
import completoDashboard from '../../tests/fixtures/completo/dashboard.json';
import completoVistas from '../../tests/fixtures/completo/vistas.json';
import minimoDashboard from '../../tests/fixtures/minimo/dashboard.json';
import minimoVistas from '../../tests/fixtures/minimo/vistas.json';

const copia = <T,>(x: unknown) => structuredClone(x) as T;

export function fixtures(caso: 'completo' | 'minimo' = 'completo') {
  const completo = caso === 'completo';
  return {
    dashboard: copia<Dashboard>((completo ? completoDashboard : minimoDashboard).cuerpo),
    vistas: copia<VistasRespuesta>((completo ? completoVistas : minimoVistas).cuerpo),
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
    modo: 'conectado',
    generado: null,
    dashboard: vi.fn(() => Promise.resolve(f.dashboard)),
    vistas: vi.fn(() => Promise.resolve(f.vistas)),
    comparar: vi.fn(() => Promise.reject(new Error('sin comparación en esta prueba'))),
    sincronizar: vi.fn(() => Promise.reject(new Error('sin sincronización en esta prueba'))),
    notas: apuntes<Nota>(),
    comidas: apuntes<Comida>(),
    ...cambios,
  };
}

export function abrir(ruta: string, fuente: Fuente = fuenteFalsa()) {
  window.location.hash = `#${ruta}`;
  return { fuente, ...render(<App fuente={fuente} />) };
}
