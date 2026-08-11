import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test/setup.ts'],

    // e2e/ belongs to Playwright. Without this, vitest tries to run the smoke specs
    // in jsdom and fails confusingly.
    include: ['src/**/*.{test,spec}.{ts,tsx}'],
    exclude: ['e2e/**', 'node_modules/**'],

    coverage: {
      // Generated code is the backend's contract, not our logic — measuring it would
      // inflate the number while proving nothing.
      exclude: ['src/generated/**', 'src/test/**', '**/*.d.ts'],
    },
  },
});
