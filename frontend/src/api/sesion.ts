// Spec 0106: cerrar la sesión de la nube (BFF de Amplify, mismo origen). El servidor revoca y quita la cookie.
// Reautenticación (sesión reciente) antes de exportar o eliminar la cuenta. La contraseña solo va al servidor propio.
export async function reautenticar(password: string): Promise<boolean> {
  const r = await fetch('/api/v1/auth/reautenticar', {
    method: 'POST',
    headers: { 'X-Notas': '1', 'Content-Type': 'application/json' },
    body: JSON.stringify({ password }),
    credentials: 'same-origin',
    cache: 'no-store',
  });
  return r.status === 204;
}

export async function cerrarSesion(): Promise<void> {
  await fetch('/api/v1/auth/salir', {
    method: 'POST',
    headers: { 'X-Notas': '1', 'Content-Type': 'application/json' },
    body: '{}',
    credentials: 'same-origin',
    cache: 'no-store',
  });
}
