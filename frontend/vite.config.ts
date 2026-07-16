import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/query': 'http://localhost:8000',
      '/evaluate': 'http://localhost:8000',
      '/diagnostics': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
      '/notes': 'http://localhost:8000',
      '/recommendations': 'http://localhost:8000',

    },
  },
})
