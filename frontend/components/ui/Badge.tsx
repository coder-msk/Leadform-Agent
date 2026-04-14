import { PropsWithChildren } from "react";

type BadgeVariant = "success" | "error" | "warning" | "info";

type BadgeProps = PropsWithChildren<{
  variant?: BadgeVariant;
  pulse?: boolean;
}>;

const variantStyles: Record<BadgeVariant, { bg: string; text: string; dot: string }> = {
  success: { bg: "bg-emerald/10", text: "text-emerald", dot: "bg-emerald" },
  error:   { bg: "bg-rose/10",    text: "text-rose",    dot: "bg-rose" },
  warning: { bg: "bg-amber/10",   text: "text-amber",   dot: "bg-amber" },
  info:    { bg: "bg-azure/10",   text: "text-azure",   dot: "bg-azure" },
};

export function Badge({ variant = "info", pulse = false, children }: BadgeProps) {
  const styles = variantStyles[variant];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium ${styles.bg} ${styles.text}`}
    >
      <span
        className={`inline-block h-1.5 w-1.5 rounded-full ${styles.dot} ${pulse ? "animate-pulse-dot" : ""}`}
      />
      {children}
    </span>
  );
}
