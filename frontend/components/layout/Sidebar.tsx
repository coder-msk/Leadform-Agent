import { PropsWithChildren } from "react";

type SidebarProps = PropsWithChildren<{
  collapsed: boolean;
  onToggle: () => void;
}>;

export function Sidebar({ collapsed, onToggle, children }: SidebarProps) {
  return (
    <>
      {/* Mobile overlay */}
      {!collapsed && (
        <div
          className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden"
          onClick={onToggle}
        />
      )}

      <aside
        className={[
          "fixed top-0 left-0 z-50 h-screen flex flex-col",
          "border-r border-border-s bg-surface-0/90 backdrop-blur-2xl",
          "transition-all duration-300 ease-in-out",
          collapsed ? "w-0 lg:w-16 overflow-hidden" : "w-[300px]",
        ].join(" ")}
      >
        {/* Brand header */}
        <div className="flex items-center justify-between border-b border-border-s px-5 py-5">
          {!collapsed && (
            <div className="animate-fade-in-up">
              <div className="flex items-center gap-2.5">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-azure to-violet">
                  <svg className="h-4 w-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div>
                  <h1 className="text-sm font-bold tracking-tight text-txt">LeadFormAgent</h1>
                  <p className="text-[10px] text-txt-3 tracking-wider uppercase">Command Center</p>
                </div>
              </div>
            </div>
          )}
          <button
            onClick={onToggle}
            className="flex h-8 w-8 items-center justify-center rounded-lg text-txt-3 hover:bg-surface-2 hover:text-txt transition-colors"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              {collapsed ? (
                <path strokeLinecap="round" strokeLinejoin="round" d="M13 5l7 7-7 7M5 5l7 7-7 7" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" d="M11 19l-7-7 7-7M19 19l-7-7 7-7" />
              )}
            </svg>
          </button>
        </div>

        {/* Content */}
        {!collapsed && (
          <div className="flex-1 overflow-y-auto px-5 py-4 space-y-5">
            {children}
          </div>
        )}

        {/* Footer */}
        {!collapsed && (
          <div className="border-t border-border-s px-5 py-3">
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-emerald animate-pulse-dot" />
              <span className="text-[10px] text-txt-3">System Online</span>
            </div>
          </div>
        )}
      </aside>
    </>
  );
}
