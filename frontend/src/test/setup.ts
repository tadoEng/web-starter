import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach, expect } from 'vitest';

afterEach(cleanup);

/**
 * Fail a test that renders a React error or warning. React's "key" warnings, invalid prop
 * types and act() violations are real defects; leaving them as console noise means nobody
 * ever reads them.
 */
const originalError = console.error;
console.error = (...args: unknown[]) => {
  originalError(...args);
  throw new Error(`console.error during test: ${String(args[0])}`);
};

/** jsdom does not implement matchMedia, which any responsive component will call. */
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => false,
  }),
});

expect.extend({});
