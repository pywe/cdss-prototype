import type { ReactNode } from 'react'

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark" aria-hidden>
            +
          </div>
          <div>
            <h1>CDSS</h1>
            <p>Synthetic telemedicine decision support</p>
          </div>
        </div>
        <div className="topbar-meta">
          <span className="badge ok">Advisory only</span>
          <span className="badge info">No commercial LLM</span>
          <a className="chip ghost" href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">
            API docs
          </a>
        </div>
      </header>
      {children}
    </div>
  )
}
