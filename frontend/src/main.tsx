import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import { client } from './generated/api-client/client.gen';
import './lib/design/tokens.css';
import './styles.css';
import { ProjectsPage } from './routes/ProjectsPage';

// Absolute API origin — the frontend and API are separate origins in every environment, so
// this is a real cross-origin call and CORS is exercised, not proxied away.
client.setConfig({
  baseUrl: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000',
});

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <ProjectsPage />
    </QueryClientProvider>
  </StrictMode>,
);
