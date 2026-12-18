// Cuotas del BFF (spec 0106, US4: T042, T044 y T046). Todo se reserva en la base, de forma atómica y antes de llamar a
// nada facturable: ni la Lambda (web y MCP) ni el correo del proveedor se usan sin reserva. Si la base no responde o
// no hay hueco, no se llama (fallo cerrado). Los contadores mensuales no se devuelven nunca: un intento, aunque falle o
// no se sepa cómo acabó, cuenta entero; solo se devuelve la plaza «en curso». Sin correos, IP ni ids en claro: la
// base los resume con la sal del despliegue. `transaccion` como en identidades.mjs.
const COMO_PUENTE = ['SET LOCAL ROLE garmin_puente', []];
export const MOTIVOS = Object.freeze({
  cerrado: [503, 'cerrado', 'El servicio no está disponible para tu cuenta en este momento.'],
  sin_evidencia: [503, 'cerrado', 'El servicio no está disponible para tu cuenta en este momento.'],
  cupo: [429, 'demasiadas', 'Has llegado al límite de uso. Prueba más tarde.'],
  sin_base: [503, 'sin_base', 'No se pudo conectar con el servicio privado.'],
});

// {ok: true, liberar()} o {ok: false, motivo}. `identidad` es la derivada en servidor ({user_id, rol}).
export async function reservarInvocacion(transaccion, identidad) {
  let fila;
  try {
    [fila] = await transaccion([COMO_PUENTE,
      ['SELECT resultado, periodo FROM garmin.reservar_invocacion($1, $2)', [identidad.user_id, identidad.rol === 'propietario']]]);
  } catch {
    return { ok: false, motivo: 'sin_base' };
  }
  if (fila?.resultado !== 'ok') return { ok: false, motivo: Object.hasOwn(MOTIVOS, fila?.resultado) ? fila.resultado : 'cerrado' };
  let liberada = false;
  return {
    ok: true,
    async liberar() {
      if (liberada || identidad.rol === 'propietario') return;
      liberada = true;
      try {
        await transaccion([COMO_PUENTE, ['SELECT garmin.liberar_invocacion($1, $2)', [identidad.user_id, fila.periodo]]]);
      } catch { /* la plaza «en curso» caduca sola en un minuto */ }
    },
  };
}

// Intentos de autenticación: 'registro' y 'correo' (correos al día y por clave) o 'login' (fallos por clave en 15 min)
export async function reservarIntento(transaccion, accion, clave) {
  const texto = String(clave ?? '').trim().toLowerCase();
  try {
    const [fila] = await transaccion([COMO_PUENTE,
      ['SELECT garmin.reservar_intento($1, $2) AS ok', [accion === 'registro' ? 'correo' : accion, texto]]]);
    return fila?.ok === true;
  } catch {
    return false;
  }
}

export async function intentoCorrecto(transaccion, clave) {
  try {
    await transaccion([COMO_PUENTE, ['SELECT garmin.intento_correcto($1)', [String(clave ?? '').trim().toLowerCase()]]]);
  } catch { /* caduca sola */ }
}
