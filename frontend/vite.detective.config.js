import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: 'dist-detective',
    rollupOptions: {
      input: fileURLToPath(new URL('./detective.html', import.meta.url)),
    },
  },
})