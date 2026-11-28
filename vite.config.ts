import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export default defineConfig(() => ({
  // Use an explicit base when CI provides one; otherwise use a relative
  // production base so the same build works on GitHub Pages and a custom domain.
  base: process.env.VITE_BASE_PATH || (process.env.NODE_ENV === 'production' ? './' : '/'),
  plugins: [react(), tailwindcss()],
  build: {
    // Game data tables make the core chunk large by nature; views are lazy-loaded.
    chunkSizeWarningLimit: 1200,
    rolldownOptions: {
      output: {
        // Keep big third-party libraries in their own long-cached chunks so a
        // game update doesn't force players to re-download them.
        codeSplitting: {
          groups: [
            { name: 'vendor-firebase', test: /node_modules[\\/](@firebase|firebase)[\\/]/, priority: 30 },
            { name: 'vendor-three', test: /node_modules[\\/]three[\\/]/, priority: 30 },
            { name: 'vendor-genai', test: /node_modules[\\/]@google[\\/]genai[\\/]/, priority: 30 },
            { name: 'vendor-react', test: /node_modules[\\/](react|react-dom|scheduler)[\\/]/, priority: 20 },
            { name: 'vendor', test: /node_modules[\\/]/, priority: 10 },
          ],
        },
      },
    },
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, '.'),
    },
  },
  server: {
    hmr: process.env.DISABLE_HMR !== 'true',
    watch: process.env.DISABLE_HMR === 'true' ? null : {},
  },
}));
