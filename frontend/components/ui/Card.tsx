import { PropsWithChildren } from "react";

type CardProps = PropsWithChildren<{
  className?: string;
  glow?: boolean;
  animate?: boolean;
}>;

export function Card({ className = "", glow = false, animate = true, children }: CardProps) {
  return (
    <section
      className={[
        "rounded-2xl border border-border-s bg-surface-1/70 p-6 backdrop-blur-xl",
        glow ? "glass-hover" : "",
        animate ? "animate-fade-in-up" : "",
        className,
      ]
        .filter(Boolean)
        .join(" ")}
    >
      {children}
    </section>
  );
}
