/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eff6ff',
          100: '#dbeafe',
          500: '#2563eb',
          600: '#1d4ed8',
          700: '#1e40af',
          900: '#1e3a8a',
        },
        verified: {
          light: '#ecfdf5',
          border: '#a7f3d0',
          text: '#065f46',
          DEFAULT: '#10b981',
          dark: '#047857',
        },
        suspicious: {
          light: '#fffbeb',
          border: '#fde68a',
          text: '#92400e',
          DEFAULT: '#f59e0b',
          dark: '#b45309',
        },
        hallucinated: {
          light: '#fff1f2',
          border: '#fecdd3',
          text: '#9f1239',
          DEFAULT: '#f43f5e',
          dark: '#be123c',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      boxShadow: {
        'subtle': '0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px -1px rgba(0, 0, 0, 0.05)',
        'card': '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05)',
        'card-hover': '0 10px 15px -3px rgba(0, 0, 0, 0.07), 0 4px 6px -4px rgba(0, 0, 0, 0.05)',
      }
    },
  },
  plugins: [],
}
