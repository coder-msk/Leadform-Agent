import { useEffect, useRef } from "react";

type LogTerminalProps = {
  logs: string[];
  maxHeight?: string;
  expanded?: boolean;
  onToggle?: () => void;
};

export function LogTerminal({
  logs,
  maxHeight = "280px",
  expanded = true,
  onToggle,
}: LogTerminalProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs.length]);

  return (
    <div className="animate-fade-in-up">
      {/* Header */}
      <button
        onClick={onToggle}
        className="flex w-full items-center justify-between rounded-t-xl border border-border-s bg-surface-2/80 px-4 py-3 text-left transition-colors hover:bg-surface-3"
      >
        <div className="flex items-center gap-2.5">
          <div className="flex gap-1">
            <span className="h-2.5 w-2.5 rounded-full bg-rose/60" />
            <span className="h-2.5 w-2.5 rounded-full bg-amber/60" />
            <span className="h-2.5 w-2.5 rounded-full bg-emerald/60" />
          </div>
          <span className="text-xs font-medium text-txt-2 tracking-wide">Agent Terminal</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-full bg-surface-3 px-2.5 py-0.5 text-[10px] font-mono text-txt-3">
            {logs.length} lines
          </span>
          <svg
            className={`h-4 w-4 text-txt-3 transition-transform duration-200 ${expanded ? "rotate-180" : ""}`}
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </button>

      {/* Terminal body */}
      {expanded && (
        <div
          className="log-terminal overflow-auto border-t-0 rounded-t-none p-4"
          style={{ maxHeight }}
        >
          {logs.length === 0 ? (
            <p className="text-txt-3/60 italic">Waiting for agent execution…</p>
          ) : (
            logs.map((line, idx) => {
              const isError = line.toLowerCase().includes("error") || line.toLowerCase().includes("fail");
              const isSuccess = line.toLowerCase().includes("success") || line.toLowerCase().includes("complete");
              const colorClass = isError ? "log-error" : isSuccess ? "log-success" : "log-info";

              return (
                <div key={`${idx}-${line.slice(0, 20)}`} className="log-line">
                  <span className="log-time select-none opacity-60">$</span>
                  <span className={colorClass}>{line}</span>
                </div>
              );
            })
          )}
          <div ref={bottomRef} />
        </div>
      )}
    </div>
  );
}
