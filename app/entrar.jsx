'use client';
// Entrada, alta, verificación y recuperación (spec 0103; spec 0106, T024). Al entrar, el panel en /panel/. La sesión
// es una cookie HttpOnly que pone el servidor: aquí no se guarda nada (ni en memoria duradera ni en el almacenamiento
// del navegador) y los mensajes no dicen si un correo existe.
import { useEffect, useRef, useState } from 'react';

const AVISO_VERSION = 'borrador-1';  // T053: el texto definitivo lo aprueba el propietario antes de abrir el registro
const MODOS = {
  entrar: 'Entrar', registro: 'Crear cuenta', recuperar: 'Recuperar contraseña', reenviar: 'Reenviar verificación',
  restablecer: 'Nueva contraseña',
};

async function enviarA(ruta, datos) {
  const r = await fetch(ruta, { method: 'POST', cache: 'no-store', credentials: 'same-origin',
                                headers: { 'X-Notas': '1', 'Content-Type': 'application/json' },
                                body: JSON.stringify(datos) });
  const cuerpo = r.status === 204 ? {} : await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, mensaje: cuerpo.message };
}

export default function Entrar({ token = null, aviso = null }) {
  const [modo, setModo] = useState(token ? 'restablecer' : 'entrar');
  const [mensaje, setMensaje] = useState(aviso === 'verificado' ? 'Correo confirmado. Ya puedes entrar.' : '');
  const [error, setError] = useState('');
  const [ocupado, setOcupado] = useState(false);
  const titulo = useRef(null);
  useEffect(() => { titulo.current?.focus(); }, [modo]);

  function cambiar(nuevo) {
    setModo(nuevo);
    setError('');
    setMensaje('');
  }

  async function enviar(event) {
    event.preventDefault();
    const datos = Object.fromEntries(new FormData(event.currentTarget));
    setOcupado(true);
    setError('');
    setMensaje('');
    try {
      if (modo === 'entrar') {
        const r = await enviarA('/api/v1/login', { email: datos.email, password: datos.password });
        if (!r.ok) throw Error(r.mensaje || 'No se ha podido entrar.');
        window.location.assign('/panel/index.html');
        return;
      }
      if (modo === 'registro') {
        if (datos.password !== datos.repetir) throw Error('Las dos contraseñas no coinciden.');
        if (!datos.aviso) throw Error('Para crear la cuenta tienes que aceptar el aviso de privacidad.');
        const r = await enviarA('/api/v1/auth/registro', { email: datos.email, password: datos.password,
                                                          aviso: AVISO_VERSION, ...(datos.nombre ? { nombre: datos.nombre } : {}) });
        if (!r.ok) throw Error(r.mensaje || 'No se ha podido crear la cuenta.');
        setMensaje('Si se puede crear la cuenta, te llegará un correo para confirmarla. Ábrelo y después entra.');
      } else if (modo === 'recuperar' || modo === 'reenviar') {
        const ruta = modo === 'recuperar' ? '/api/v1/auth/recuperar' : '/api/v1/auth/verificacion/reenviar';
        const r = await enviarA(ruta, { email: datos.email });
        if (!r.ok) throw Error(r.mensaje || 'No se ha podido enviar.');
        setMensaje('Si el correo tiene una cuenta, te llegará un mensaje en unos minutos.');
      } else if (modo === 'restablecer') {
        if (datos.password !== datos.repetir) throw Error('Las dos contraseñas no coinciden.');
        const r = await enviarA('/api/v1/auth/restablecer', { token, password: datos.password });
        if (!r.ok) throw Error(r.mensaje || 'No se ha podido cambiar la contraseña.');
        window.history.replaceState(null, '', '/');  // el enlace no se queda en la barra ni en el historial
        cambiar('entrar');
        setMensaje('Contraseña cambiada. Entra con la nueva.');
      }
    } catch (e) {
      setError(e.message);
    }
    setOcupado(false);
  }

  const campo = { padding: 12, borderRadius: 10, border: '1px solid #667085', fontSize: 16, background: '#fff',
                  color: '#101828', width: '100%', boxSizing: 'border-box' };
  const enlace = { background: 'none', border: 0, color: '#93c5fd', textDecoration: 'underline', padding: 4,
                   fontSize: 15, cursor: 'pointer' };
  const nuevaClave = modo === 'registro' || modo === 'restablecer';
  return (
    <main style={{ maxWidth: 420, margin: '10vh auto', padding: 24, fontFamily: 'Inter, system-ui, sans-serif' }}>
      <p style={{ fontSize: 15, margin: 0, opacity: 0.8 }}>Garmin-Claude</p>
      <h1 ref={titulo} tabIndex={-1} style={{ fontSize: 24, margin: '4px 0 20px' }}>{MODOS[modo]}</h1>
      <form onSubmit={enviar} style={{ display: 'grid', gap: 10 }} noValidate={false}>
        {modo !== 'restablecer' && (<>
          <label htmlFor="email">Correo electrónico</label>
          <input id="email" name="email" type="email" autoComplete="email" required maxLength={254} style={campo} />
        </>)}
        {modo === 'registro' && (<>
          <label htmlFor="nombre">Nombre visible (opcional)</label>
          <input id="nombre" name="nombre" type="text" autoComplete="nickname" maxLength={80} style={campo} />
        </>)}
        {(modo === 'entrar' || nuevaClave) && (<>
          <label htmlFor="password">{nuevaClave ? 'Contraseña nueva (mínimo 12 caracteres)' : 'Contraseña'}</label>
          <input id="password" name="password" type="password" required maxLength={128} minLength={nuevaClave ? 12 : 1}
                 autoComplete={nuevaClave ? 'new-password' : 'current-password'} style={campo}
                 aria-describedby={nuevaClave ? 'ayuda-clave' : undefined} />
          {nuevaClave && <small id="ayuda-clave">Puedes pegarla o usar un gestor de contraseñas.</small>}
        </>)}
        {nuevaClave && (<>
          <label htmlFor="repetir">Repite la contraseña</label>
          <input id="repetir" name="repetir" type="password" required maxLength={128} minLength={12}
                 autoComplete="new-password" style={campo} />
        </>)}
        {modo === 'registro' && (
          <label style={{ display: 'flex', gap: 8, alignItems: 'flex-start', fontSize: 15 }}>
            <input type="checkbox" name="aviso" value="si" required style={{ width: 20, height: 20 }} />
            <span>He leído el aviso de privacidad: los datos de mi cuenta son solo míos y puedo exportarlos o borrarlos.
              Las altas están cerradas mientras no se abra el registro.</span>
          </label>
        )}
        <button disabled={ocupado} style={{ ...campo, marginTop: 8, border: 0, background: '#2563eb', color: '#fff',
                                            fontWeight: 600, cursor: 'pointer' }}>
          {ocupado ? 'Un momento…' : MODOS[modo]}
        </button>
      </form>
      <p role="alert" style={{ color: '#fda29b', minHeight: 24 }}>{error}</p>
      <p role="status" aria-live="polite" style={{ minHeight: 24 }}>{mensaje}</p>
      <nav aria-label="Otras opciones" style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
        {Object.entries(MODOS).filter(([m]) => m !== modo && m !== 'restablecer').map(([m, texto]) => (
          <button key={m} type="button" onClick={() => cambiar(m)} style={enlace}>{texto}</button>
        ))}
      </nav>
    </main>
  );
}
