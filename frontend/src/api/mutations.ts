import { useMutation, useQuery, useQueryClient, type QueryKey } from '@tanstack/react-query';
import type { Apuntes } from '@/data/source';

/** Lectura y escritura de apuntes (notas y comidas). Tras escribir se vuelve a leer lo guardado; sin reintentos. */
export function useApuntes<T, Nuevo, Cambio>(clave: QueryKey, api: Apuntes<T, Nuevo, Cambio>) {
  const cliente = useQueryClient();
  const lista = useQuery({ queryKey: clave, queryFn: ({ signal }) => api.listar(signal) });
  const alTerminar = () => cliente.invalidateQueries({ queryKey: clave });
  const crear = useMutation({ mutationFn: (datos: Nuevo) => api.crear(datos), onSuccess: alTerminar });
  const editar = useMutation({
    mutationFn: ({ id, datos }: { id: number; datos: Cambio }) => api.editar(id, datos),
    onSuccess: alTerminar,
  });
  const borrar = useMutation({ mutationFn: (id: number) => api.borrar(id), onSuccess: alTerminar });
  const fallo = crear.error ?? editar.error ?? borrar.error;
  const limpiar = () => {
    crear.reset();
    editar.reset();
    borrar.reset();
  };
  return { lista, crear, editar, borrar, fallo, limpiar };
}
