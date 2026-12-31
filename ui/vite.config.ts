import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // The UI talks only to the GraphQL BFF.
    proxy: { '/graphql': 'http://localhost:8080' },
  },
});
