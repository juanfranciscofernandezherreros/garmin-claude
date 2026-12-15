import path from 'node:path';
import os from 'node:os';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

const raiz = import.meta.dirname;

// La página conectada se sirve en 5180 y la API vive en 5182, las dos solo en 127.0.0.1.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  base: './',
  publicDir: false,
  resolve: { alias: { '@': path.join(raiz, 'src') } },
  server: { host: '127.0.0.1', port: 5180, strictPort: true },
  preview: { host: '127.0.0.1', port: 5180, strictPort: true },
  cacheDir: path.join(os.tmpdir(), 'garmin-claude-vite'),
  build: {
    outDir: process.env.BUILD_OUT_DIR ?? path.join(os.tmpdir(), 'garmin-claude-dist'),
    emptyOutDir: true,
    sourcemap: false,
  },
});
