import { useSearchParams } from 'react-router';

const sinFicha = (p: URLSearchParams) => {
  const n = new URLSearchParams(p);
  n.delete('sesion');
  n.delete('actividad');
  return n;
};

/** La ficha abierta va en la dirección (?sesion= o ?actividad=): «atrás» la cierra. */
export function useFicha() {
  const [parametros, poner] = useSearchParams();
  const abrir = (clave: 'sesion' | 'actividad', valor: string) =>
    poner((p) => {
      const n = sinFicha(p);
      n.set(clave, valor);
      return n;
    });
  return {
    sesion: parametros.get('sesion'),
    actividad: parametros.get('actividad'),
    abrirSesion: (fecha: string) => abrir('sesion', fecha),
    abrirActividad: (id: number) => abrir('actividad', String(id)),
    cerrar: () => poner(sinFicha, { replace: true }),
  };
}
