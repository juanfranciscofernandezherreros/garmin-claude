import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from '@/app/App';
import { crearFuente } from '@/app/config';
import '@/styles/theme.css';

const raiz = document.getElementById('raiz');
if (!raiz) throw new Error('Falta el elemento raíz');
try {
  const fuente = crearFuente();
  createRoot(raiz).render(
    <StrictMode>
      <App fuente={fuente} />
    </StrictMode>,
  );
} catch (error) {
  // Un snapshot ausente o roto: se dice, en vez de dejar la página en blanco
  raiz.textContent = error instanceof Error ? error.message : 'No se ha podido abrir el dashboard.';
}
