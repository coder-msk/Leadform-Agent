type HeaderProps = {
  isRunning: boolean;
  progressPercent: number;
  leadsLoaded: number;
  sidebarCollapsed: boolean;
  onToggleSidebar: () => void;
};

export function Header({
  isRunning,
  progressPercent,
  leadsLoaded,
  sidebarCollapsed,
  onToggleSidebar,
}: HeaderProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-border-s bg-surface-0/80 backdrop-blur-xl">
      {/* Progress bar */}
      <div className="h-[2px] w-full bg-transparent">
        {isRunning && (
          <div
            className="h-full progress-bar-gradient transition-all duration-500 ease-out"
            style={{ width: `${progressPercent}%` }}
          />
        )}
      </div>

      <div className="flex items-center justify-between px-6 py-4">
        <div className="flex items-center gap-4">
          {/* Mobile sidebar toggle */}
          {sidebarCollapsed && (
            <button
              onClick={onToggleSidebar}
              className="flex h-9 w-9 items-center justify-center rounded-lg text-txt-3 hover:bg-surface-2 hover:text-txt transition-colors lg:hidden"
            >
              <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
          )}

          {/* Breadcrumb */}
          <div className="flex items-center gap-2 text-sm">
            <span className="text-txt-3">Dashboard</span>
            <svg className="h-3 w-3 text-txt-3/50" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
            </svg>
            <span className="text-txt font-medium">Automation Control</span>
          </div>
        </div>

        <div className="flex items-center gap-4">
          {/* Leads counter */}
          <div className="hidden sm:flex items-center gap-2 rounded-lg bg-surface-2 px-3 py-1.5">
            <svg className="h-3.5 w-3.5 text-txt-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <span className="text-xs text-txt-2 font-mono">{leadsLoaded} leads</span>
          </div>

          {/* Circular progress */}
          {isRunning && (
            <div className="relative flex h-9 w-9 items-center justify-center">
              <svg className="h-9 w-9 -rotate-90" viewBox="0 0 36 36">
                <circle
                  cx="18"
                  cy="18"
                  r="14"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2.5"
                  className="text-surface-3"
                />
                <circle
                  cx="18"
                  cy="18"
                  r="14"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2.5"
                  strokeLinecap="round"
                  className="text-azure"
                  strokeDasharray={`${(progressPercent / 100) * 88} 88`}
                />
              </svg>
              <span className="absolute text-[9px] font-bold text-txt-2">{progressPercent}%</span>
            </div>
          )}

          {/* Status dot */}
          <div className="flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-full ${isRunning ? "bg-azure animate-pulse-dot" : "bg-emerald"}`} />
            <span className="text-[11px] text-txt-3">{isRunning ? "Running" : "Ready"}</span>
          </div>
        </div>
      </div>
    </header>
  );
}
