// Spec 0103 (T009) y 0106 (T024): con una sesión válida (comprobada en el servidor contra el proveedor y la cuenta
// vinculada y activa, no solo por tener la cookie), el panel de siempre en /panel/; sin ella, la entrada.
import { cookies } from 'next/headers';
import { redirect } from 'next/navigation';
import { COOKIE, identidadDeSesion } from './_lib/auth.mjs';
import { transaccion } from './_lib/base.mjs';
import { admitir } from './_lib/identidades.mjs';
import { proveedorAmplify } from './_lib/sesion.mjs';
import Entrar from './entrar.jsx';

export const dynamic = 'force-dynamic';

async function sesionValida(valor) {
  if (!valor) return false;
  try {
    return Boolean(await identidadDeSesion({ proveedor: proveedorAmplify(), cookie: valor,
                                             admitir: (sujeto, verificado) => admitir(transaccion, sujeto, verificado) }));
  } catch {
    return false;  // proveedor o base caídos: se enseña la entrada, sin datos
  }
}

export default async function Inicio({ searchParams }) {
  if (await sesionValida((await cookies()).get(COOKIE)?.value)) redirect('/panel/index.html');
  const p = (await searchParams) ?? {};
  const token = typeof p.token === 'string' && /^[A-Za-z0-9._~-]{8,512}$/.test(p.token) ? p.token : null;
  const aviso = p.verificado === '1' ? 'verificado' : (token ? 'restablecer' : null);
  return <Entrar token={token} aviso={aviso} />;
}
