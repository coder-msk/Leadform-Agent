type Accent = "azure" | "emerald" | "rose" | "amber";

type MetricsCardProps = {
  label: string;
  value: string | number;
  icon: React.ReactNode;
  accent?: Accent;
  hint?: string;
};

const accentStyles: Record<Accent, { bar: string; dot: string; glow: string }> = {
  azure:   { bar: "accent-bar-azure",   dot: "bg-azure",   glow: "shadow-glow-azure" },
  emerald: { bar: "accent-bar-emerald", dot: "bg-emerald", glow: "shadow-glow-emerald" },
  rose:    { bar: "accent-bar-rose",    dot: "bg-rose",    glow: "shadow-glow-rose" },
  amber:   { bar: "accent-bar-amber",   dot: "bg-amber",   glow: "" },
};

export function MetricsCard({ label, value, icon, accent = "azure", hint }: MetricsCardProps) {
  const styles = accentStyles[accent];

  return (
    <article
      className={[
        "group relative overflow-hidden rounded-2xl border border-border-s bg-surface-1/70 p-6 backdrop-blur-xl",
        "transition-all duration-300 hover:border-border-m hover:-translate-y-1",
        styles.bar,
      ].join(" ")}
    >
      {/* Subtle glow on hover */}
      <div className={`absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 ${styles.glow} pointer-events-none`} />

      <div className="relative flex items-start justify-between">
        <div>
          <p className="text-xs font-medium uppercase tracking-[0.18em] text-txt-3">{label}</p>
          <div className="mt-3 flex items-center gap-2.5">
            <span className={`inline-block h-2 w-2 rounded-full ${styles.dot} animate-pulse-dot`} />
            <p className="text-3xl font-bold tracking-tight text-txt">{value}</p>
          </div>
          {hint && <p className="mt-2 text-xs text-txt-3">{hint}</p>}
        </div>
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-surface-2 text-txt-3 group-hover:text-txt transition-colors">
          {icon}
        </div>
      </div>
    </article>
  );
}
