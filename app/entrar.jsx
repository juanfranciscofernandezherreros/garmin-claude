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

  const nuevaClave = modo === 'registro' || modo === 'restablecer';
  const otros = Object.entries(MODOS).filter(([m]) => m !== modo && m !== 'restablecer');
  // Pie de la tarjeta: la invitación principal según el modo; el resto, como enlaces secundarios
  const principal = modo === 'entrar' ? ['¿No tienes una cuenta?', 'registro'] : ['¿Ya tienes una cuenta?', 'entrar'];
  return (
    <main className="acceso">
      <style>{ESTILO}</style>
      <section className="tarjeta" aria-labelledby="titulo-acceso">
        {modo !== 'entrar' && (
          <button type="button" className="volver" onClick={() => {
            if (modo === 'restablecer') window.history.replaceState(null, '', '/');  // sin el token en la barra
            cambiar('entrar');
          }}>
            <span aria-hidden="true">←</span> Volver
          </button>
        )}
        <p className="marca">Garmin-Claude</p>
        <h1 id="titulo-acceso" ref={titulo} tabIndex={-1}>{MODOS[modo]}</h1>
        <p className="lema">{LEMAS[modo]}</p>
        <form onSubmit={enviar} className="formulario" noValidate={false}>
          {modo === 'registro' && (<div className="campo">
            <label htmlFor="nombre">Nombre <span className="opcional">(opcional)</span></label>
            <input id="nombre" name="nombre" type="text" autoComplete="nickname" maxLength={80} placeholder="Cómo quieres que te llamemos" />
          </div>)}
          {modo !== 'restablecer' && (<div className="campo">
            <label htmlFor="email">Correo electrónico</label>
            <input id="email" name="email" type="email" autoComplete="email" required maxLength={254} placeholder="tu@correo.com" />
          </div>)}
          {(modo === 'entrar' || nuevaClave) && (<div className="campo">
            <label htmlFor="password">{nuevaClave ? 'Contraseña nueva (mínimo 6 caracteres)' : 'Contraseña'}</label>
            <input id="password" name="password" type="password" required maxLength={128} minLength={nuevaClave ? 6 : 1}
                   autoComplete={nuevaClave ? 'new-password' : 'current-password'} placeholder="••••••"
                   aria-describedby={nuevaClave ? 'ayuda-clave' : undefined} />
            {nuevaClave && <small id="ayuda-clave" className="ayuda">Puedes pegarla o usar un gestor de contraseñas.</small>}
          </div>)}
          {nuevaClave && (<div className="campo">
            <label htmlFor="repetir">Repite la contraseña</label>
            <input id="repetir" name="repetir" type="password" required maxLength={128} minLength={6}
                   autoComplete="new-password" placeholder="••••••" />
          </div>)}
          {modo === 'registro' && (
            <label className="aviso">
              <input type="checkbox" name="aviso" value="si" required />
              <span>He leído el aviso de privacidad: los datos de mi cuenta son solo míos y puedo exportarlos o
                borrarlos cuando quiera.</span>
            </label>
          )}
          <button className="principal" disabled={ocupado}>{ocupado ? 'Un momento…' : MODOS[modo]}</button>
        </form>
        <p role="alert" className="error">{error}</p>
        <p role="status" aria-live="polite" className="mensaje">{mensaje}</p>
        <nav aria-label="Otras opciones" className="pie">
          <p>{principal[0]}{' '}
            <button type="button" className="enlace fuerte" onClick={() => cambiar(principal[1])}>{MODOS[principal[1]]}</button>
          </p>
          <p className="secundarios">
            {otros.filter(([m]) => m !== principal[1]).map(([m, texto]) => (
              <button key={m} type="button" className="enlace" onClick={() => cambiar(m)}>{texto}</button>
            ))}
          </p>
        </nav>
      </section>
    </main>
  );
}

const LEMAS = {
  entrar: 'Tu panel de entrenamiento, donde lo dejaste.',
  registro: 'Crea tu cuenta y empieza a seguir tu preparación.',
  recuperar: 'Te enviaremos un enlace para elegir una contraseña nueva.',
  reenviar: 'Te volvemos a enviar el correo para confirmar tu cuenta.',
  restablecer: 'Elige una contraseña nueva para tu cuenta.',
};

// Dirección de arte: tarjeta blanca centrada sobre un degradado azul profundo, campos rellenos en gris claro,
// botón azul a todo el ancho y la invitación a cambiar de modo al pie. Contrastes AA sobre blanco.
const ESTILO = `
.acceso { min-height: 100vh; box-sizing: border-box; display: grid; place-items: center; padding: 32px 16px;
  font-family: Inter, system-ui, -apple-system, 'Segoe UI', sans-serif;
  background: radial-gradient(120% 90% at 100% 0%, #38bdf8 0%, rgba(56,189,248,0) 45%),
              linear-gradient(135deg, #020a2e 0%, #0b2a8f 55%, #1677e8 100%); }
.tarjeta { width: 100%; max-width: 400px; box-sizing: border-box; background: #fff; color: #0f172a;
  border-radius: 24px; padding: 36px 28px 24px; box-shadow: 0 24px 60px rgba(2, 10, 46, .45); }
.volver { margin: -16px 0 12px -8px; display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 10px; font: inherit; font-size: 14px; font-weight: 600; color: #1d4ed8; background: #eef2ff;
  border: 0; border-radius: 999px; cursor: pointer; }
.volver:hover { background: #e0e7ff; }
.volver:focus-visible { outline: 2px solid #1d4ed8; outline-offset: 2px; }
.marca { margin: 0; text-align: center; font-size: 13px; font-weight: 600; letter-spacing: .08em;
  text-transform: uppercase; color: #1d4ed8; }
.tarjeta h1 { margin: 8px 0 6px; text-align: center; font-size: 30px; line-height: 1.15; font-weight: 800;
  letter-spacing: -.01em; outline: none; }
.lema { margin: 0 0 24px; text-align: center; font-size: 15px; color: #475569; }
.formulario { display: grid; gap: 16px; }
.campo { display: grid; gap: 6px; }
.campo label { font-size: 14px; font-weight: 600; color: #1e293b; }
.opcional { font-weight: 400; color: #64748b; }
.campo input { width: 100%; box-sizing: border-box; padding: 12px 14px; font-size: 16px; color: #0f172a;
  background: #eef1f5; border: 1px solid #e2e8f0; border-radius: 10px; transition: border-color .15s, box-shadow .15s; }
.campo input::placeholder { color: #64748b; }
.campo input:focus { outline: none; background: #fff; border-color: #1d4ed8; box-shadow: 0 0 0 3px rgba(29, 78, 216, .2); }
.ayuda { font-size: 13px; color: #475569; }
.aviso { display: flex; gap: 10px; align-items: flex-start; font-size: 14px; color: #334155; line-height: 1.45; }
.aviso input { width: 18px; height: 18px; margin-top: 2px; accent-color: #1d4ed8; flex: none; }
.principal { margin-top: 4px; width: 100%; padding: 13px; font-size: 16px; font-weight: 700; color: #fff;
  background: #1d4ed8; border: 0; border-radius: 10px; cursor: pointer; transition: background .15s; }
.principal:hover { background: #1e40af; }
.principal:focus-visible { outline: 3px solid #93c5fd; outline-offset: 2px; }
.principal:disabled { background: #64748b; cursor: progress; }
.error { margin: 12px 0 0; min-height: 20px; font-size: 14px; color: #b42318; text-align: center; }
.mensaje { margin: 4px 0 0; min-height: 20px; font-size: 14px; color: #166534; text-align: center; }
.error:empty, .mensaje:empty { margin: 0; min-height: 0; }
.pie { margin-top: 20px; padding-top: 18px; border-top: 1px solid #e2e8f0; text-align: center; font-size: 15px; color: #334155; }
.pie p { margin: 0; }
.secundarios { margin-top: 10px !important; display: flex; flex-wrap: wrap; justify-content: center; gap: 4px 16px; }
.enlace { background: none; border: 0; padding: 4px 2px; font: inherit; font-size: 14px; color: #1d4ed8; cursor: pointer; }
.enlace.fuerte { font-size: 15px; font-weight: 700; }
.enlace:hover { text-decoration: underline; }
.enlace:focus-visible { outline: 2px solid #1d4ed8; outline-offset: 2px; border-radius: 4px; }
@media (max-width: 420px) { .tarjeta { padding: 28px 20px 20px; border-radius: 20px; } .tarjeta h1 { font-size: 26px; } }
`;
