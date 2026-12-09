import { HashRouter } from 'react-router';
import type { Fuente } from '@/data/source';
import { Providers } from './providers';
import { Rutas } from './router';

// Rutas con «#»: funcionan igual servidas que abriendo el fichero con file://
export function App({ fuente }: { fuente: Fuente }) {
  return (
    <Providers fuente={fuente}>
      <HashRouter>
        <Rutas />
      </HashRouter>
    </Providers>
  );
}
