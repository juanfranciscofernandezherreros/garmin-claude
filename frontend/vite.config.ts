import path from 'node:path';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

const raiz = import.meta.dirname;

// La página conectada se sirve en 5180 y la API vive en 5182, las dos solo en 127.0.0.1.
// En modo «offline» sale un único script clásico (sin módulos), que funciona al abrir el fichero con file://.
export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwindcss()],
  base: './',
  publicDir: false,
  resolve: { alias: { '@': path.join(raiz, 'src') } },
  server: { host: '127.0.0.1', port: 5180, strictPort: true },
  preview: { host: '127.0.0.1', port: 5180, strictPort: true },
  build:
    mode === 'offline'
      ? {
          outDir: 'dist-offline',
          emptyOutDir: true,
          sourcemap: false,
          cssCodeSplit: false,
          // La fuente local (Inter, ~350 KB) va dentro del CSS como data:, sin ficheros aparte (spec 0094)
          assetsInlineLimit: 1_000_000,
          modulePreload: false,
          chunkSizeWarningLimit: 2000,
          // Un solo script: la ayuda de Vite para cargar trozos no tiene nada que cargar, y su import.meta sobra
          rolldownOptions: {
            transform: { define: { 'import.meta': '{}' } },
            output: { format: 'iife' as const, codeSplitting: false },
          },
        }
      : { outDir: 'dist-react', emptyOutDir: true, sourcemap: false },
}));
