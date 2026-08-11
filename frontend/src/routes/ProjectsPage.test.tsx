import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import type { ReactNode } from 'react';
import { describe, expect, it, vi } from 'vitest';

import { ProjectsPage } from './ProjectsPage';

// Mock the API module, not fetch — the generated client is the seam, so the test exercises
// the component's behaviour rather than transport plumbing.
vi.mock('../api/projects', async () => {
  const actual = await vi.importActual<typeof import('../api/projects')>('../api/projects');
  return { ...actual, useProjects: vi.fn() };
});
const { useProjects } = await import('../api/projects');

function wrap(ui: ReactNode) {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(<QueryClientProvider client={qc}>{ui}</QueryClientProvider>);
}

const mocked = vi.mocked(useProjects);

describe('ProjectsPage', () => {
  it('shows a loading state while pending', () => {
    mocked.mockReturnValue({ isPending: true, isError: false } as never);
    wrap(<ProjectsPage />);
    expect(screen.getByLabelText('Loading projects')).toBeInTheDocument();
  });

  it('teaches the user what belongs here when empty', () => {
    mocked.mockReturnValue({
      isPending: false,
      isError: false,
      data: { items: [], total: 0 },
    } as never);
    wrap(<ProjectsPage />);
    // An empty state must say what goes here and offer the action — not just "no data".
    expect(screen.getByText('No projects yet.')).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: 'New project' }).length).toBeGreaterThan(0);
  });

  it('reports failure with a retry affordance', () => {
    mocked.mockReturnValue({
      isPending: false,
      isError: true,
      error: new Error('boom'),
      refetch: vi.fn(),
    } as never);
    wrap(<ProjectsPage />);
    expect(screen.getByRole('alert')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Try again' })).toBeInTheDocument();
  });

  it('renders records, including a null description, without crashing', () => {
    mocked.mockReturnValue({
      isPending: false,
      isError: false,
      data: {
        total: 2,
        items: [
          { id: 'p-001', name: 'Apollo', description: 'Standard.', status: 'active', owner_id: 'o' },
          { id: 'p-003', name: 'Minimal', description: null, status: 'draft', owner_id: 'o' },
        ],
      },
    } as never);
    wrap(<ProjectsPage />);
    expect(screen.getByText('Apollo')).toBeInTheDocument();
    expect(screen.getByText('Minimal')).toBeInTheDocument();
    // Null optional renders as a placeholder, not "null" or a blank cell.
    expect(screen.getByText('—')).toBeInTheDocument();
  });

  it('has exactly one level-1 heading', () => {
    mocked.mockReturnValue({ isPending: true, isError: false } as never);
    wrap(<ProjectsPage />);
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1);
  });
});
