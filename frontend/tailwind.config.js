/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172033",
        mist: "#eef4f8",
        teal: "#2c7a7b",
        sand: "#d8c3a5",
        coral: "#d8705b",
      },
      fontFamily: {
        sans: ["'Manrope'", "ui-sans-serif", "system-ui"],
      },
      boxShadow: {
        panel: "0 20px 60px rgba(23, 32, 51, 0.12)",
      },
    },
  },
  plugins: [],
};
