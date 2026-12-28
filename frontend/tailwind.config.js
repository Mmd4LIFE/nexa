/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0B0C10",
          900: "#12141A",
          800: "#1A1D26",
          700: "#242833",
        },
        sand: {
          50: "#F7F3EC",
          100: "#EDE6D9",
          200: "#D9CBB3",
        },
        bronze: {
          400: "#D4B483",
          500: "#C4A574",
          600: "#A88754",
        },
        sage: {
          400: "#8AAEA4",
          500: "#7C9A92",
        },
      },
      fontFamily: {
        display: ["Fraunces", "serif"],
        sans: ["Outfit", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 18px 50px rgba(0,0,0,0.28)",
      },
    },
  },
  plugins: [],
};
