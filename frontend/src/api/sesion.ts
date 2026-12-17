// Spec 0106: cerrar la sesión de la nube (BFF de Amplify, mismo origen). El servidor revoca y quita la cookie.
export async function cerrarSesion(): Promise<void> {
  await fetch('/api/v1/auth/salir', {
    method: 'POST',
    headers: { 'X-Notas': '1', 'Content-Type': 'application/json' },
    body: '{}',
    credentials: 'same-origin',
    cache: 'no-store',
  });
}
