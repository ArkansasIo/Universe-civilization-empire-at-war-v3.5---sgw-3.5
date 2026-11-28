import React from 'react';

/** Shown while a lazily loaded view's code is being fetched. */
export const ViewLoading: React.FC = () => (
  <div
    role="status"
    aria-live="polite"
    className="flex items-center justify-center gap-3 py-24 text-xs font-mono uppercase tracking-[0.2em] text-[#8fb0c6]"
  >
    <span className="w-4 h-4 border-2 border-[#6fd3ff]/30 border-t-[#6fd3ff] rounded-full animate-spin" />
    Loading sector data…
  </div>
);

interface BoundaryProps {
  children: React.ReactNode;
}

interface BoundaryState {
  error: Error | null;
}

/**
 * Catches render errors and failed chunk loads inside a single view so one
 * broken screen (or a stale chunk after a redeploy) doesn't blank the whole app.
 * Give it `key={activeRoute}` so navigating away resets it.
 */
export class ViewErrorBoundary extends React.Component<BoundaryProps, BoundaryState> {
  state: BoundaryState = { error: null };

  static getDerivedStateFromError(error: Error): BoundaryState {
    return { error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error('View failed to render:', error, info.componentStack);
  }

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;

    const isChunkError = /dynamically imported module|Importing a module script failed|Failed to fetch/i.test(
      error.message
    );

    return (
      <div className="p-6 border border-red-500/40 bg-[#1a0808]/90 text-red-100 space-y-3">
        <div className="text-[10px] font-mono uppercase tracking-[0.2em] text-red-300">
          {isChunkError ? 'Update available' : 'This screen hit an error'}
        </div>
        <p className="text-sm">
          {isChunkError
            ? 'A newer version of the game was deployed. Reload to get the latest files.'
            : 'Something went wrong drawing this screen. The rest of your empire is unaffected.'}
        </p>
        {!isChunkError && <pre className="text-[11px] text-red-200/70 whitespace-pre-wrap">{error.message}</pre>}
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="px-3 py-1.5 bg-red-500/20 hover:bg-red-500/30 border border-red-400/50 text-xs font-mono uppercase cursor-pointer"
          >
            Reload
          </button>
          {!isChunkError && (
            <button
              type="button"
              onClick={() => this.setState({ error: null })}
              className="px-3 py-1.5 border border-white/20 hover:border-white/50 text-xs font-mono uppercase cursor-pointer"
            >
              Try again
            </button>
          )}
        </div>
      </div>
    );
  }
}
