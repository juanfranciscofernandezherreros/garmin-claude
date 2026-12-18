// Solo para pruebas. Cada instancia tiene sesiones y registros independientes.
import { readFileSync } from 'node:fs';

export function escenario() {
  const cuentas = JSON.parse(readFileSync(new URL('../../backend/tests/fixtures/multiusuario.json', import.meta.url), 'utf8'));
  const llamadas = [];
  const doble = servicio => async () => {
    llamadas.push(servicio);
    throw new Error('Invocación inesperada de ' + servicio);
  };
  return {
    cuentas, llamadas,
    auth: async nombre => {
      const cuenta = Object.hasOwn(cuentas, nombre) && cuentas[nombre];
      if (!cuenta || cuenta.estado === 'revocada') return null;
      return { user: { id: 'prueba-' + nombre, emailVerified: cuenta.estado !== 'pendiente' } };
    },
    lambda: doble('Lambda'), garmin: doble('Garmin'), ia: doble('IA'),
  };
}
