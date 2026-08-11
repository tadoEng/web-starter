import { useProjects } from '../api/projects';

/**
 * Reference screen. Demonstrates the frontend-craft rules the package asserts:
 * hierarchy before components (one h1, one primary action, quiet metadata), all five async
 * states, a table that becomes record rows rather than a crushed grid on mobile, and the
 * accessibility floor (roles, labels, visible focus via tokens.css).
 */
export function ProjectsPage() {
  const { data, isPending, isError, error, refetch } = useProjects();

  return (
    <main className="page">
      <header className="page__head">
        <h1>Projects</h1>
        <button type="button" className="btn btn--primary">
          New project
        </button>
      </header>

      {isPending && (
        <div className="skeleton" aria-busy="true" aria-label="Loading projects">
          <span className="skeleton__row" />
          <span className="skeleton__row" />
          <span className="skeleton__row" />
        </div>
      )}

      {isError && (
        <div role="alert" className="state state--error">
          <p>We couldn&rsquo;t load your projects.</p>
          <p className="state__detail">{error instanceof Error ? error.message : 'Unknown error'}</p>
          <button type="button" onClick={() => void refetch()}>
            Try again
          </button>
        </div>
      )}

      {data && data.total === 0 && (
        <div className="state state--empty">
          <p>No projects yet.</p>
          <p className="state__detail">
            Projects group the work you deliver. Create the first one to get started.
          </p>
          <button type="button" className="btn btn--primary">
            New project
          </button>
        </div>
      )}

      {data && data.total > 0 && (
        <>
          <ul className="records">
            {data.items.map((p) => (
              <li key={p.id} className="record">
                <span className="record__name">{p.name}</span>
                <span className={`badge badge--${p.status}`}>{p.status}</span>
                <span className="record__desc">{p.description ?? '—'}</span>
              </li>
            ))}
          </ul>
          <p className="muted">{data.total} projects</p>
        </>
      )}
    </main>
  );
}
