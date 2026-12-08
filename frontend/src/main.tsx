import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from '@/app/App';
import { crearFuente } from '@/app/config';
import '@/styles/theme.css';

const raiz = document.getElementById('raiz');
if (!raiz) throw new Error('Falta el elemento raíz');
createRoot(raiz).render(
  <StrictMode>
    <App fuente={crearFuente()} />
  </StrictMode>,
);
