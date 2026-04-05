/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0f172a",
        mist: "#f4f1ea",
        ember: "#b45309",
        pine: "#0f766e",
        danger: "#b91c1c",
        cloud: "#f8fafc",
      },
      boxShadow: {
        panel: "0 18px 48px rgba(15, 23, 42, 0.08)",
      },
      fontFamily: {
        sans: ["Manrope", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      backgroundImage: {
        "app-glow":
          "radial-gradient(circle at top left, rgba(16,185,129,0.06), transparent 24%), radial-gradient(circle at top right, rgba(148,163,184,0.08), transparent 22%)",
      },
    },
  },
  plugins: [],
};
