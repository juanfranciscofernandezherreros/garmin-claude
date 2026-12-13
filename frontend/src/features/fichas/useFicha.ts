import { useSearchParams } from 'react-router';

const sinFicha = (p: URLSearchParams) => {
  const n = new URLSearchParams(p);
  n.delete('sesion');
  n.delete('entrada');
  n.delete('actividad');
  return n;
};

/**
 * La ficha abierta va en la dirección: «atrás» la cierra. `?sesion=` es la fecha (el día), `&entrada=` una sesión
 * concreta de ese día (spec 0099) y `?actividad=` una actividad.
 */
export function useFicha() {
  const [parametros, poner] = useSearchParams();
  const abrir = (nuevos: Record<string, string>) =>
    poner((p) => {
      const n = sinFicha(p);
      for (const [clave, valor] of Object.entries(nuevos)) n.set(clave, valor);
      return n;
    });
  return {
    sesion: parametros.get('sesion'),
    entrada: parametros.get('entrada'),
    actividad: parametros.get('actividad'),
    abrirSesion: (fecha: string) => abrir({ sesion: fecha }),
    abrirEntrada: (fecha: string, id: string) => abrir({ sesion: fecha, entrada: id }),
    abrirActividad: (id: number) => abrir({ actividad: String(id) }),
    cerrar: () => poner(sinFicha, { replace: true }),
  };
}
