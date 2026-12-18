// Nombres cortos para los tipos generados del OpenAPI: aquí no se define ninguna forma a mano.
import type { components } from './generated/schema';

export type Esquemas = components['schemas'];
export type Dashboard = Esquemas['DashboardResponse'];
export type Estado = Esquemas['EstadoResponse'];
export type VistasRespuesta = Esquemas['VistasResponse'];
export type Vistas = Esquemas['Vistas'];
// Spec 0106 (P6): sin plan, lo que no depende de él (actividades y báscula)
export type VistasParciales = Esquemas['VistasParciales'];
export type ConActividad = Pick<Vistas, 'actividad'>;
export type FichaRespuesta = Esquemas['DetalleActividadResponse'];
export type Comparacion = Esquemas['ComparacionResponse'];
export type Nota = Esquemas['Nota'];
export type Comida = Esquemas['Comida'];
export type Registro = Esquemas['Registro'];
export type Recalculo = Esquemas['Recalculo'];
export type RegistroDatos = Esquemas['RegistroDatos'];
export type NotaNueva = Esquemas['NotaNueva'];
export type NotaCambio = Esquemas['NotaCambio'];
export type ComidaNueva = Esquemas['ComidaNueva'];
export type ComidaCambio = Esquemas['ComidaCambio'];
export type ResultadoSync = Esquemas['SyncResponse'];
// Spec 0106: una cuenta sin datos o sin plan recibe `views` nulo; el resto del panel trabaja con vistas completas
export type VistasConDatos = VistasRespuesta & { views: Vistas };
export type Cuenta = Esquemas['CuentaResponse'];
export type Borrador = Esquemas['BorradorResponse'];
export type PaginaExportacion = Esquemas['ExportacionPagina'];
export type ComprobacionGarmin = Esquemas['ComprobacionResponse']; // spec 0107
export type CuentaCambio = Esquemas['CuentaCambio'];
export type SeccionPlan = 'carreras' | 'semanas' | 'detalle' | 'dias' | 'textos';
