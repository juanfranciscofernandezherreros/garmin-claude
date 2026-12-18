import { Navigate, Route, Routes } from 'react-router';
import { AppLayout } from '@/components/layout/AppLayout';
import { ActivityListPage } from '@/features/actividad/ActivityListPage';
import { AgendaPage } from '@/features/agenda/AgendaPage';
import { CuentaPage } from '@/features/cuenta/CuentaPage';
import { ArticulosPage } from '@/features/articulos/ArticulosPage';
import { EntrenamientosPage } from '@/features/entrenamientos/EntrenamientosPage';
import { FormaPage } from '@/features/forma/FormaPage';
import { HoyPage } from '@/features/hoy/HoyPage';
import { NotasPage } from '@/features/notas/NotasPage';
import { NutricionPage } from '@/features/nutricion/NutricionPage';
import { PesoPage } from '@/features/peso/PesoPage';
import { PlanPage } from '@/features/plan/PlanPage';
import { ResumenPage } from '@/features/resumen/ResumenPage';
import { SeguimientoPage } from '@/features/seguimiento/SeguimientoPage';

export function Rutas() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Navigate to="/hoy" replace />} />
        <Route path="hoy" element={<HoyPage />} />
        <Route path="resumen" element={<ResumenPage />} />
        <Route path="agenda" element={<AgendaPage />} />
        <Route path="forma" element={<FormaPage />} />
        <Route path="actividad" element={<ActivityListPage />} />
        <Route path="plan" element={<PlanPage />} />
        <Route path="articulos/:id?" element={<ArticulosPage />} />
        <Route path="nutricion" element={<NutricionPage />} />
        <Route path="notas" element={<NotasPage />} />
        <Route path="peso" element={<PesoPage />} />
        <Route path="entrenamientos" element={<EntrenamientosPage />} />
        <Route path="seguimiento" element={<SeguimientoPage />} />
        <Route path="cuenta" element={<CuentaPage />} />
        <Route path="*" element={<Navigate to="/hoy" replace />} />
      </Route>
    </Routes>
  );
}
