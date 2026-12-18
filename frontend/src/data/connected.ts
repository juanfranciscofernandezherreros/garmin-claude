import { crearCliente, datos, type Cliente } from '@/api/client';
import { ApiError } from '@/api/errors';
import type { FichaRespuesta, VistasRespuesta } from '@/api/types';
import type { Fuente } from './source';

export function fuenteConectada(origen?: string, cliente: Cliente = crearCliente(origen)): Fuente {
  return {
    // openapi-fetch convierte las tuplas del esquema en listas: se recupera el tipo generado
    estado: (signal) => datos(cliente.GET('/api/v1/estado', { signal })),
    vistas: (signal) => datos(cliente.GET('/api/v1/vistas', { signal })) as Promise<VistasRespuesta>,
    ficha: (id, signal) =>
      datos(
        cliente.GET('/api/v1/vistas/actividad/{actividad_id}', { params: { path: { actividad_id: id } }, signal }),
      ) as Promise<FichaRespuesta>,
    comparar: (a, b, signal) => datos(cliente.GET('/api/v1/comparacion', { params: { query: { a, b } }, signal })),
    sincronizar: () => datos(cliente.POST('/api/v1/sync', {})),
    notas: {
      listar: async (signal) => (await datos(cliente.GET('/api/v1/notas', { signal }))).items,
      crear: (body) => datos(cliente.POST('/api/v1/notas', { body })),
      editar: (id, body) =>
        datos(cliente.PATCH('/api/v1/notas/{nota_id}', { params: { path: { nota_id: id } }, body })),
      borrar: (id) => datos(cliente.DELETE('/api/v1/notas/{nota_id}', { params: { path: { nota_id: id } } })),
    },
    recalculo: {
      proponer: () => datos(cliente.GET('/api/v1/recalculo', {})),
      aplicar: () => datos(cliente.POST('/api/v1/recalculo', {})),
    },
    cuenta: (signal) => datos(cliente.GET('/api/v1/cuenta', { signal })),
    gestion: {
      cambiar: (body) => datos(cliente.PATCH('/api/v1/cuenta', { body })),
      privacidad: (finalidad, aceptada, version_aviso) =>
        datos(cliente.PUT('/api/v1/cuenta/privacidad', { body: { finalidad, aceptada, version_aviso } })),
      exportar: (cursor) =>
        cursor
          ? datos(cliente.GET('/api/v1/cuenta/exportacion', { params: { query: { cursor } } }))
          : datos(cliente.POST('/api/v1/cuenta/exportacion', { body: { confirmar: true } })),
      comprobarGarmin: () => datos(cliente.POST('/api/v1/garmin-personal/comprobacion', {})),
      eliminar: (confirmacion, clave) =>
        datos(
          cliente.POST('/api/v1/cuenta/eliminacion', {
            body: { confirmacion },
            params: { header: { 'Idempotency-Key': clave } },
          }),
        ),
    },
    borrador: {
      leer: async (signal) => {
        try {
          return await datos(cliente.GET('/api/v1/plan/borrador', { signal }));
        } catch (e) {
          if (e instanceof ApiError && e.estado === 404) return null; // todavía no hay borrador
          throw e;
        }
      },
      poner: (seccion, clave, valor, version) =>
        datos(
          cliente.PUT('/api/v1/plan/borrador/{seccion}/{clave}', {
            params: { path: { seccion, clave } },
            body: { expected_version: version, datos: valor as string },
          }),
        ),
      quitar: (seccion, clave, version) =>
        datos(
          cliente.DELETE('/api/v1/plan/borrador/{seccion}/{clave}', {
            params: { path: { seccion, clave }, query: { expected_version: version } },
          }),
        ),
      borrar: (version) =>
        datos(cliente.DELETE('/api/v1/plan/borrador', { params: { query: { expected_version: version } } })),
      publicar: (versionBorrador) =>
        datos(
          cliente.POST('/api/v1/plan/borrador/publicar', {
            body: { confirmar: true, version_borrador: versionBorrador },
          }),
        ),
    },
    seguimiento: {
      listar: async (signal) => (await datos(cliente.GET('/api/v1/seguimiento', { signal }))).items,
      guardar: (r) =>
        datos(cliente.PUT('/api/v1/seguimiento/{fecha}', { params: { path: { fecha: r.fecha } }, body: r.datos })),
      borrar: (fecha) => datos(cliente.DELETE('/api/v1/seguimiento/{fecha}', { params: { path: { fecha } } })),
    },
    comidas: {
      listar: async (signal) => (await datos(cliente.GET('/api/v1/comidas', { signal }))).items,
      crear: (body) => datos(cliente.POST('/api/v1/comidas', { body })),
      editar: (id, body) =>
        datos(cliente.PATCH('/api/v1/comidas/{comida_id}', { params: { path: { comida_id: id } }, body })),
      borrar: (id) => datos(cliente.DELETE('/api/v1/comidas/{comida_id}', { params: { path: { comida_id: id } } })),
    },
  };
}
