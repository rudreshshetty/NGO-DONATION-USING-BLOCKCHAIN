import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        forest: "#0B1D16",
        river: "#2D5B7A",
        offwhite: "#F5F1E8",
        beige: "#D6C8B2",
        charcoal: "#050505",
        moss: "#4B6B50",
      },
      fontFamily: {
        editorial: ["Oswald", "sans-serif"], // Bold condensed headlines
        body: ["Inter", "sans-serif"],
        activist: ["Stencil", "Impact", "sans-serif"],
      },
    },
  },
  plugins: [],
};
export default config;