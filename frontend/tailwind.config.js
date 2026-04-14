/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        "base":       "#09090B",
        "surface-0":  "#0F0F12",
        "surface-1":  "#141418",
        "surface-2":  "#1A1A1F",
        "surface-3":  "#222228",
        "border-s":   "rgba(255,255,255,0.06)",
        "border-m":   "rgba(255,255,255,0.10)",
        "border-l":   "rgba(255,255,255,0.15)",
        "txt":        "#F4F4F5",
        "txt-2":      "#A1A1AA",
        "txt-3":      "#71717A",
        "azure":      "#0070F3",
        "azure-dim":  "#0060D0",
        "emerald":    "#10B981",
        "rose":       "#F43F5E",
        "amber":      "#F59E0B",
        "violet":     "#8B5CF6",
      },
      boxShadow: {
        "glow-azure":   "0 0 24px rgba(0,112,243,0.25)",
        "glow-emerald": "0 0 24px rgba(16,185,129,0.20)",
        "glow-rose":    "0 0 24px rgba(244,63,94,0.20)",
        "glow-violet":  "0 0 24px rgba(139,92,246,0.20)",
        "depth-sm":     "0 2px 8px rgba(0,0,0,0.3)",
        "depth-md":     "0 8px 24px rgba(0,0,0,0.4)",
        "depth-lg":     "0 16px 48px rgba(0,0,0,0.5)",
      },
      fontFamily: {
        sans:  ["Inter", "system-ui", "sans-serif"],
        mono:  ["JetBrains Mono", "Fira Code", "SF Mono", "Menlo", "monospace"],
      },
      borderRadius: {
        "xl":  "1rem",
        "2xl": "1.25rem",
        "3xl": "1.5rem",
      },
      animation: {
        "fade-in-up":  "fadeInUp 0.5s ease-out both",
        "shimmer":     "shimmer 2s ease-in-out infinite",
        "pulse-dot":   "pulse-dot 2s ease-in-out infinite",
        "gradient":    "gradient-shift 3s ease infinite",
      },
    },
  },
  plugins: [],
};
