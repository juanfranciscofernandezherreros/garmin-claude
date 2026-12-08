// Fechas del calendario del dispositivo, solo para decidir qué se enseña.
const dos = (n: number) => String(n).padStart(2, '0');
export const iso = (d: Date) => `${d.getFullYear()}-${dos(d.getMonth() + 1)}-${dos(d.getDate())}`;
export const hoyIso = () => iso(new Date());
export const sumarDias = (fecha: string, n: number) => {
  const d = new Date(`${fecha}T00:00`);
  d.setDate(d.getDate() + n);
  return iso(d);
};
export const lunesDe = (fecha: string) => {
  const d = new Date(`${fecha.slice(0, 10)}T00:00`);
  return sumarDias(iso(d), -((d.getDay() + 6) % 7));
};
export const diasEntre = (desde: string, hasta: string) =>
  Math.round((new Date(`${hasta}T00:00`).getTime() - new Date(`${desde}T00:00`).getTime()) / 864e5);
export const diaMes = (fecha: string) => `${fecha.slice(8, 10)}/${fecha.slice(5, 7)}`;
