// Spec 0103 (T009): con sesión, el panel de siempre (la web de React de frontend/, compilada en /panel/); sin ella,
// el formulario de entrada. La cookie no se lee aquí más que para saber si existe: la valida la API en cada petición.
import { cookies } from 'next/headers';
import { redirect } from 'next/navigation';
import Entrar from './entrar.jsx';

export const dynamic = 'force-dynamic';

export default async function Inicio() {
  if ((await cookies()).get('__Host-garmin')) redirect('/panel/index.html');
  return <Entrar />;
}
