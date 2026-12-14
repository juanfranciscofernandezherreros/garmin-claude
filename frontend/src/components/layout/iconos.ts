import {
  Activity,
  BookOpen,
  CalendarDays,
  CircleCheck,
  ClipboardList,
  House,
  LayoutDashboard,
  FileUp,
  Scale,
  StickyNote,
  TrendingUp,
  Utensils,
  type LucideIcon,
} from 'lucide-react';

/** Un icono por sección (Lucide, ya en el proyecto). La ruta sale de `app/tabs.ts`. */
export const ICONO_SECCION: Record<string, LucideIcon> = {
  hoy: House,
  resumen: LayoutDashboard,
  agenda: CalendarDays,
  forma: TrendingUp,
  actividad: Activity,
  plan: ClipboardList,
  articulos: BookOpen,
  nutricion: Utensils,
  notas: StickyNote,
  peso: Scale,
  entrenamientos: FileUp,
  seguimiento: CircleCheck,
};

/** Las cuatro secciones fijas de la barra inferior móvil; el resto está en «Más». */
export const RUTAS_BARRA_MOVIL = ['hoy', 'agenda', 'actividad', 'forma'] as const;
