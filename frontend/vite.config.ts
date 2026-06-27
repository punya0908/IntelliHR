import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // Listen on 0.0.0.0
    port: 5173,
    watch: {
      usePolling: true, // Needed for reliable HMR inside Docker containers
    },
    hmr: {
      clientPort: 5173,
    }
  }
})
