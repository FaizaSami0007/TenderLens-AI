/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#172B4D",
          900: "#172B4D",
        },
        teal: {
          DEFAULT: "#168C85",
          600: "#168C85",
          700: "#11706A",
        },
        canvas: "#F5F7FA",
        surface: "#FFFFFF",
        border: "#E4E7EC",
        ink: {
          DEFAULT: "#243247",
          muted: "#667085",
        },
        status: {
          success: "#168C85",
          warning: "#D69E36",
          error: "#D9534F",
          info: "#2563EB",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
    },
  },
  plugins: [],
};
