// Spec 0098: cargar, elegir, revisar y crear, con la API simulada y datos inventados.
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ApiError } from '@/api/errors';
import { Providers } from '@/app/providers';
import {
  interpretarPdf,
  listarPendientes,
  publicarSesion,
  reprogramarSesion,
  type Resultado,
  type Sesion,
} from '@/features/entrenamientos/api';
import { EntrenamientosPage } from '@/features/entrenamientos/EntrenamientosPage';
import { textoPaso } from '@/features/entrenamientos/pasos';
import { fixtures, fuenteFalsa } from '@/test/render';

vi.mock('@/features/entrenamientos/api', () => ({
  MAXIMO_PDF_BYTES: 10_000_000,
  interpretarPdf: vi.fn(),
  publicarSesion: vi.fn(),
  reprogramarSesion: vi.fn(),
  listarPendientes: vi.fn(),
}));

const base: Omit<Sesion, 'id' | 'nombre' | 'fecha' | 'pasos'> = {
  deporte: 'carrera',
  avisos: [],
  publicable: true,
  compatible: true,
  destacada: false,
};
const SESIONES: Sesion[] = [
  {
    ...base,
    id: 'a',
    nombre: 'Rodaje',
    fecha: '2099-01-05',
    pasos: [{ tipo: 'interval', fin: 'time', valor: 2400, ritmo: null }],
  },
  {
    ...base,
    id: 'b',
    nombre: 'Series',
    fecha: '2099-01-07',
    destacada: true,
    pasos: [
      {
        tipo: 'repeat',
        repeticiones: 6,
        pasos: [
          { tipo: 'interval', fin: 'distance', valor: 400, ritmo: null },
          { tipo: 'recovery', fin: 'time', valor: 90, ritmo: null },
        ],
      },
    ],
  },
  {
    ...base,
    id: 'c',
    nombre: 'Bici',
    fecha: '2099-01-09',
    deporte: 'otro',
    pasos: [],
    publicable: false,
    compatible: false,
    avisos: ['No es una sesión de carrera: no se puede crear.'],
  },
];

const resultado = (estado: Resultado['estado']): Resultado => ({
  idempotencyKey: 'k',
  estado,
  fechaProgramada: '2099-01-08',
  mensaje: `Mensaje de ${estado}.`,
});

const interpretar = vi.mocked(interpretarPdf);
const publicar = vi.mocked(publicarSesion);

beforeEach(() => {
  interpretar.mockReset();
  publicar.mockReset();
  vi.mocked(listarPendientes).mockResolvedValue({ pendientes: [] });
  interpretar.mockResolvedValue({ importacionId: 'imp', expiraEn: '2099-01-01T00:00:00Z', sesiones: SESIONES });
});

async function cargar(
  fichero = new File(['%PDF-1.4'], 'mes.pdf', { type: 'application/pdf' }),
  fuente = fuenteFalsa(),
) {
  const usuario = userEvent.setup({ applyAccept: false });
  render(
    <Providers fuente={fuente}>
      <MemoryRouter>
        <EntrenamientosPage />
      </MemoryRouter>
    </Providers>,
  );
  await usuario.upload(screen.getByLabelText('PDF del mes'), fichero);
  await usuario.click(screen.getByRole('button', { name: 'Leer PDF' }));
  return usuario;
}

async function elegirSeries() {
  const usuario = await cargar();
  await usuario.click(await screen.findByRole('button', { name: /^Revisar Series/ }));
  return usuario;
}

const crear = () => screen.getByRole('button', { name: 'Crear en Garmin' });

async function confirmar(usuario: ReturnType<typeof userEvent.setup>) {
  await usuario.click(crear());
  await usuario.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Sí, crear' }));
}

describe('Entrenamientos: leer y elegir', () => {
  it('enseña todas las sesiones con fecha y pasos, destaca el miércoles y no elige nada', async () => {
    await cargar();
    expect(await screen.findByText('Sesiones del PDF (3 de 3)')).toBeInTheDocument();
    const series = screen.getByRole('article', { name: /Miércoles, 7 de enero: Series/ });
    expect(series).toHaveTextContent('Series del miércoles');
    expect(series).toHaveTextContent('6 × (Intervalo · 400 m, Recuperación · 1 min 30 s)');
    expect(screen.getByRole('article', { name: /: Bici/ })).toHaveTextContent('No se puede crear en Garmin');
    expect(screen.queryByRole('button', { name: 'Crear en Garmin' })).not.toBeInTheDocument();
    expect(publicar).not.toHaveBeenCalled();
  });

  it('filtra las series de miércoles', async () => {
    const usuario = await cargar();
    await usuario.selectOptions(await screen.findByLabelText('Filtrar sesiones'), 'series');
    expect(screen.getAllByRole('article')).toHaveLength(1);
  });

  it.each([
    ['otro formato', new File(['x'], 'mes.txt'), 'El fichero tiene que ser un PDF.'],
    ['demasiado grande', new File([new Uint8Array(10_000_001)], 'mes.pdf'), 'El PDF supera los 10 MB.'],
  ])('no envía un fichero de %s', async (_, fichero, mensaje) => {
    await cargar(fichero);
    expect(screen.getByRole('alert')).toHaveTextContent(mensaje);
    expect(interpretar).not.toHaveBeenCalled();
  });

  it('dice por qué no se ha podido leer', async () => {
    interpretar.mockRejectedValue(new ApiError('validacion', 'El PDF está protegido con contraseña.'));
    await cargar();
    expect(await screen.findByRole('alert')).toHaveTextContent('protegido');
    expect(screen.queryByRole('article')).not.toBeInTheDocument();
  });
});

describe('Entrenamientos: revisar y crear', () => {
  it('editar, cancelar la confirmación y volver no escribe nada', async () => {
    const usuario = await elegirSeries();
    await usuario.clear(screen.getByLabelText('Nombre'));
    await usuario.type(screen.getByLabelText('Nombre'), 'Otro nombre');
    await usuario.click(crear());
    await usuario.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Cancelar' }));
    await usuario.click(screen.getByRole('button', { name: 'Volver a la lista' }));
    expect(publicar).not.toHaveBeenCalled();
  });

  it('envía solo la sesión revisada, con lo corregido, al confirmar', async () => {
    publicar.mockResolvedValue(resultado('programado'));
    const usuario = await elegirSeries();
    await usuario.clear(screen.getByLabelText('Paso 1: repeticiones'));
    await usuario.type(screen.getByLabelText('Paso 1: repeticiones'), '8');
    await usuario.type(screen.getByLabelText('Paso 1. 1: ritmo rápido'), '4:30');
    await usuario.clear(screen.getByLabelText('Fecha'));
    await usuario.type(screen.getByLabelText('Fecha'), '2099-01-08');
    await usuario.click(crear());
    expect(publicar).not.toHaveBeenCalled();
    await usuario.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Sí, crear' }));

    expect(await screen.findByRole('status')).toHaveTextContent('Creado y programado');
    expect(publicar).toHaveBeenCalledTimes(1);
    const [clave, cuerpo] = publicar.mock.calls[0] ?? [];
    expect(clave).toMatch(/^[0-9a-f-]{36}$/);
    expect(cuerpo).toMatchObject({ importacionId: 'imp', sesionId: 'b', confirmada: true });
    expect(cuerpo?.entrenamiento.fecha).toBe('2099-01-08');
    expect(cuerpo?.entrenamiento.pasos[0]).toMatchObject({
      repeticiones: 8,
      pasos: [{ ritmo: { lento: 270, rapido: 270 } }, { valor: 90 }],
    });
    expect(crear()).toBeDisabled();
  });

  it('no deja confirmar sin fecha ni con pasos incompletos', async () => {
    const usuario = await elegirSeries();
    await usuario.clear(screen.getByLabelText('Fecha'));
    await usuario.click(crear());
    expect(screen.getByRole('alert')).toHaveTextContent('Falta la fecha.');
    await usuario.type(screen.getByLabelText('Fecha'), '2099-01-08');
    await usuario.click(screen.getByRole('button', { name: 'Añadir paso' }));
    await usuario.click(crear());
    expect(screen.getByRole('alert')).toHaveTextContent('Falta la cantidad');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('una doble pulsación en la confirmación envía una sola vez', async () => {
    publicar.mockReturnValue(new Promise(() => undefined));
    const usuario = await elegirSeries();
    await usuario.click(crear());
    await usuario.dblClick(screen.getByRole('button', { name: 'Sí, crear' }));
    expect(publicar).toHaveBeenCalledTimes(1);
    expect(screen.getByRole('button', { name: 'Creando…' })).toBeDisabled();
  });

  it.each([
    ['creado_sin_programar', 'Creado, sin programar'],
    ['resultado_desconocido', 'Resultado desconocido'],
  ] as const)('con %s lo dice y no deja volver a crear', async (estado, titulo) => {
    publicar.mockResolvedValue(resultado(estado));
    const usuario = await elegirSeries();
    await confirmar(usuario);
    expect(await screen.findByRole('status')).toHaveTextContent(titulo);
    expect(screen.queryByText('Creado y programado')).not.toBeInTheDocument();
    expect(crear()).toBeDisabled();
  });

  it('si no se pudo programar, reintenta solo la programación', async () => {
    publicar.mockResolvedValue({ ...resultado('creado_sin_programar'), puedeReprogramar: true });
    vi.mocked(reprogramarSesion).mockResolvedValue(resultado('programado'));
    const usuario = await elegirSeries();
    await confirmar(usuario);
    await usuario.click(await screen.findByRole('button', { name: 'Reintentar la programación' }));
    expect(await screen.findByText('Creado y programado')).toBeInTheDocument();
    expect(reprogramarSesion).toHaveBeenCalledWith('k');
    expect(publicar).toHaveBeenCalledTimes(1);
  });

  it('un rechazo de Garmin deja volver a intentarlo con otra clave', async () => {
    publicar.mockResolvedValueOnce(resultado('fallido')).mockResolvedValueOnce(resultado('programado'));
    const usuario = await elegirSeries();
    await confirmar(usuario);
    expect(await screen.findByRole('status')).toHaveTextContent('No se ha creado');
    await confirmar(usuario);
    const [primera, segunda] = publicar.mock.calls.map(([clave]) => clave);
    expect(segunda).not.toBe(primera);
  });

  it('sin respuesta, pregunta otra vez con la misma clave y lo mismo', async () => {
    publicar
      .mockRejectedValueOnce(new ApiError('sin_programa', 'No responde el programa del dashboard.'))
      .mockResolvedValueOnce(resultado('programado'));
    const usuario = await elegirSeries();
    await confirmar(usuario);
    expect(await screen.findByRole('alert')).toHaveTextContent('No responde');
    expect(crear()).toBeDisabled();
    await usuario.click(screen.getByRole('button', { name: 'Comprobar el resultado' }));
    expect(await screen.findByRole('status')).toHaveTextContent('Creado y programado');
    expect(publicar.mock.calls[1]).toEqual(publicar.mock.calls[0]);
  });
});

describe('Entrenamientos: sesión repetida (spec 0099, H09)', () => {
  const repetida: Resultado = { ...resultado('en_progreso'), idSesionPlan: 'ficha-1', duplicada: true };

  async function confirmarRepetida(estadoEnPlan: 'programada' | 'creada_sin_programar') {
    const f = fixtures();
    const dias = f.vistas.views.planPestana.diasPorFecha;
    const modelo = Object.values(dias).flatMap((d) => d.sesiones)[0];
    if (!modelo) throw new Error('las fixtures no traen ninguna sesión');
    dias['2099-01-08'] = {
      sesiones: [{ ...modelo, id: 'ficha-1', estado: estadoEnPlan }],
      pendientes: [],
      actividadesIds: [],
    };
    // Pendientes todavía la da en curso: se lee a la vez que las vistas
    vi.mocked(listarPendientes).mockResolvedValue({
      pendientes: [
        {
          ...repetida,
          estado: 'en_progreso',
          nombre: 'Series',
          detalleDisponible: true,
          idSesionPlan: 'ficha-1',
          incierta: false,
          puedeReprogramar: false,
        },
      ],
    });
    publicar.mockResolvedValue(repetida);
    const usuario = userEvent.setup({ applyAccept: false });
    await cargar(undefined, fuenteFalsa({ vistas: () => Promise.resolve(f.vistas) }));
    await usuario.click(await screen.findByRole('button', { name: /^Revisar Series/ }));
    await confirmar(usuario);
  }

  it('si PLAN ya la tiene programada, lo dice aunque pendientes la dé en curso', async () => {
    await confirmarRepetida('programada');
    expect(await screen.findByText('Ya tienes esta sesión en esa fecha.')).toBeInTheDocument();
    expect(screen.queryByText('Mensaje de en_progreso.')).not.toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Ver en PLAN' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Actualizar estado' })).not.toBeInTheDocument();
    expect(publicar).toHaveBeenCalledTimes(1);
  });

  it('mientras no conste programada, deja actualizar el estado sin volver a enviar', async () => {
    await confirmarRepetida('creada_sin_programar');
    const actualizar = await screen.findByRole('button', { name: 'Actualizar estado' });
    await userEvent.click(actualizar);
    expect(publicar).toHaveBeenCalledTimes(1);
  });
});

describe('textoPaso', () => {
  it('escribe distancias, tiempos y ritmos en español', () => {
    expect(textoPaso({ tipo: 'interval', fin: 'distance', valor: 1500, ritmo: { lento: 280, rapido: 270 } })).toBe(
      'Intervalo · 1,5 km a 4:30–4:40 /km',
    );
    expect(textoPaso({ tipo: 'warmup', fin: 'lap.button', valor: null, ritmo: null })).toBe(
      'Calentamiento · hasta pulsar vuelta',
    );
  });
});
