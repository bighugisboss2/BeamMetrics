/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          black: '#0b0b0b',
          graphite: '#111111',
          gold: '#FFC107',
          goldDark: '#D18F00',
          goldLight: '#FFE08A',
          amber: '#f59e0b',
        },
      },
    },
  },
  plugins: [],
} 