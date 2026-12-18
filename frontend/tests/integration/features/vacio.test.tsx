// Spec 0106 (T033): una cuenta nueva, sin actividades ni plan, en todas las pestañas que pintan vistas.
import { screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import type { Estado, VistasRespuesta } from '@/api/types';
import { PESTANAS } from '@/app/tabs';
import { abrir, fixtures, fuenteFalsa } from '@/test/render';

function cuentaNueva() {
  const f = fixtures();
  const vistas: VistasRespuesta = { ...f.vistas, views: null, estado_datos: 'sin_datos', estado_plan: 'ausente' };
  const estado: Estado = {
    ...f.estado,
    actividades: 0,
    estado_datos: 'sin_datos',
    estado_plan: 'ausente',
    capabilities: { notas: true, comidas: true, sincronizar: false, publicar_garmin: false, interpretar_pdf: false },
  };
  return fuenteFalsa({ vistas: () => Promise.resolve(vistas), estado: () => Promise.resolve(estado) });
}

describe('cuenta nueva', () => {
  it.each(PESTANAS.filter((p) => !['notas', 'entrenamientos'].includes(p.ruta)).map((p) => p.ruta))(
    '%s enseña cómo empezar y ningún dato inventado',
    async (ruta) => {
      abrir(`/${ruta}`, cuentaNueva());
      expect(await screen.findByRole('heading', { name: 'Crea tu planificación' })).toBeTruthy();
      expect(screen.getByText(/La conexión con Garmin no está disponible/)).toBeTruthy();
      expect(await screen.findByText('El borrador está vacío.')).toBeTruthy();
      expect(screen.queryByText(/Media de prueba|km\/sem|min\/km/)).toBeNull();
      expect(screen.queryByRole('button', { name: /Sincronizar/ })).toBeNull();
    },
  );
});

describe('capacidades de una cuenta ordinaria (T040)', () => {
  it('Entrenamientos dice que no está disponible y no ofrece subir un PDF', async () => {
    abrir('/entrenamientos', cuentaNueva());
    expect(await screen.findByText(/no están disponibles para tu cuenta/)).toBeTruthy();
    expect(screen.queryByLabelText(/PDF/i)).toBeNull();
  });
});
