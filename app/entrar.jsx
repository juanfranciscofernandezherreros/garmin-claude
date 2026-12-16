'use client';
// Formulario de entrada de la cuenta propietaria (spec 0103). Al entrar, el panel de siempre en /panel/.
import { useState } from 'react';

export default function Entrar() {
  const [mensaje, setMensaje] = useState('');
  const [ocupado, setOcupado] = useState(false);
  async function enviar(event) {
    event.preventDefault();
    setOcupado(true);
    setMensaje('');
    try {
      const r = await fetch('/api/v1/login', {
        method: 'POST', headers: { 'X-Notas': '1', 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(event.currentTarget))), cache: 'no-store',
      });
      if (!r.ok) throw Error((await r.json().catch(() => ({}))).message || 'No se ha podido entrar.');
      window.location.assign('/panel/index.html');
    } catch (error) {
      setMensaje(error.message);
      setOcupado(false);
    }
  }
  const campo = { padding: 12, borderRadius: 10, border: '1px solid #d0d5dd', fontSize: 16 };
  return (
    <main style={{ maxWidth: 400, margin: '14vh auto', padding: 24, fontFamily: 'Inter, system-ui, sans-serif' }}>
      <h1 style={{ fontSize: 22, marginBottom: 24 }}>Garmin-Claude</h1>
      <form onSubmit={enviar} style={{ display: 'grid', gap: 12 }}>
        <label htmlFor="email">Correo electrónico</label>
        <input id="email" name="email" type="email" autoComplete="email" required style={campo} />
        <label htmlFor="password">Contraseña</label>
        <input id="password" name="password" type="password" autoComplete="current-password" required style={campo} />
        <button disabled={ocupado} style={{ ...campo, marginTop: 8, border: 0, background: '#2563eb', color: '#fff', fontWeight: 600 }}>
          {ocupado ? 'Entrando…' : 'Entrar'}
        </button>
      </form>
      <p role="status" style={{ color: '#b42318', minHeight: 24 }}>{mensaje}</p>
    </main>
  );
}
