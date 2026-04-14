import { InputHTMLAttributes } from "react";

type InputProps = InputHTMLAttributes<HTMLInputElement> & {
  label?: string;
  icon?: React.ReactNode;
};

export function Input({ label, icon, className = "", ...props }: InputProps) {
  return (
    <div className={`w-full ${className}`}>
      {label && (
        <label className="mb-1.5 block text-xs font-medium text-txt-3 tracking-wide">
          {label}
        </label>
      )}
      <div className="relative">
        {icon && (
          <span className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-txt-3">
            {icon}
          </span>
        )}
        <input
          className={[
            "w-full rounded-xl border border-border-s bg-surface-0 px-4 py-3 text-sm text-txt",
            "placeholder:text-txt-3/60 outline-none",
            "transition-all duration-200",
            "focus:border-azure focus:ring-2 focus:ring-azure/20",
            "hover:border-border-m",
            icon ? "pl-10" : "",
          ].join(" ")}
          {...props}
        />
      </div>
    </div>
  );
}
