/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#07080C",
          900: "#0E1016",
          800: "#161922",
          700: "#222733",
        },
        sand: {
          50: "#F4EFE8",
          100: "#E7E0D4",
          200: "#CFC4B2",
        },
        bronze: {
          400: "#E8B07A",
          500: "#D4925A",
          600: "#B5743F",
        },
        sage: {
          400: "#8FB5AB",
          500: "#6F9A90",
        },
      },
      fontFamily: {
        display: ["Newsreader", "serif"],
        sans: ["Manrope", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 18px 50px rgba(0,0,0,0.28)",
      },
    },
  },
  plugins: [],
};
