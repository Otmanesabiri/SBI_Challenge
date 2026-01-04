import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/dialogue': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
      '/vision': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
      '/tts': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
      '/rag': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      }
    }
  }
})
