import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#09131d",
        panel: "#102131",
        signal: "#8fd3ff",
        alert: "#ffd166",
        critical: "#ff6b6b",
      },
      fontFamily: {
        sans: ["Segoe UI", "Helvetica Neue", "Arial", "sans-serif"],
      },
      boxShadow: {
        signal:
          "0 0 0 1px rgba(143, 211, 255, 0.18), 0 20px 40px rgba(0, 0, 0, 0.2)",
      },
    },
  },
  plugins: [],
};

export default config;
