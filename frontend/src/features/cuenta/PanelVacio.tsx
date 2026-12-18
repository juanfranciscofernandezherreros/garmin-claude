// Spec 0106 (T033): una cuenta sin actividades o sin plan. Dice qué falta y cómo empezar; no enseña cifras, consejos
// ni el plan de nadie. Las pestañas que no dependen del plan (Notas, Entrenamientos) siguen funcionando.
import { Link } from 'react-router';
import { useEstado } from '@/data/queries';
import { PlanBorrador } from '@/features/plan/PlanBorrador';

type Props = { estadoDatos: 'completo' | 'parcial' | 'sin_datos'; estadoPlan: 'publicado' | 'ausente' };

export function PanelVacio({ estadoDatos, estadoPlan }: Props) {
  const capacidades = useEstado().data?.capabilities;
  const sinGarmin = capacidades?.sincronizar !== true;
  return (
    <section aria-labelledby="panel-vacio" className="bg-tarjeta border-borde mt-3.5 grid gap-4 rounded-xl border p-5">
      <h2 id="panel-vacio" className="text-lg font-semibold">
        {estadoPlan === 'ausente' ? 'Crea tu planificación' : 'Aún no tienes actividades'}
      </h2>
      <ul className="text-suave grid list-disc gap-1.5 pl-5">
        {estadoDatos !== 'completo' && (
          <li>
            Aún no tienes actividades.{' '}
            {sinGarmin
              ? 'La conexión con Garmin no está disponible para tu cuenta.'
              : 'Sincroniza con Garmin para traerlas.'}
          </li>
        )}
        {estadoPlan === 'ausente' && (
          <li>Todavía no tienes plan. Puedes empezar un borrador: solo se publica cuando tú lo confirmes.</li>
        )}
        <li>
          Mientras tanto puedes usar{' '}
          <Link className="text-acento underline" to="/notas">
            Notas
          </Link>
          .
        </li>
      </ul>
      {estadoPlan === 'ausente' && <PlanBorrador />}
    </section>
  );
}
