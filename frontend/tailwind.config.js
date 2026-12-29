/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0B0914",
          900: "#13101C",
          800: "#1B1728",
          700: "#272236",
        },
        sand: {
          50: "#F7F5FF",
          100: "#E8E4F5",
          200: "#C9C2DC",
        },
        bronze: {
          400: "#B9A8FF",
          500: "#6C4CE3",
          600: "#5638C4",
        },
        sage: {
          400: "#FF7885",
          500: "#FF7885",
        },
      },
      fontFamily: {
        display: ["Inter", "Estedad", "Vazirmatn", "sans-serif"],
        sans: ["Inter", "Vazirmatn", "sans-serif"],
        fa: ["Vazirmatn", "sans-serif"],
        "fa-display": ["Estedad", "Vazirmatn", "sans-serif"],
      },
      boxShadow: {
        card: "0 18px 50px rgba(0,0,0,0.28)",
      },
    },
  },
  plugins: [],
};
