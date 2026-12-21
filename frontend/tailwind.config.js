/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Zinc-based monochrome base — clean, editorial, Linear-style
        zinc: {
          925: '#111113',
          950: '#09090b',
        },
        // Semantic status colors (kept vibrant for data clarity)
        verified: {
          DEFAULT: '#22c55e',
          dim: 'rgba(34,197,94,0.10)',
          border: 'rgba(34,197,94,0.20)',
          text: '#4ade80',
        },
        suspicious: {
          DEFAULT: '#f59e0b',
          dim: 'rgba(245,158,11,0.10)',
          border: 'rgba(245,158,11,0.20)',
          text: '#fbbf24',
        },
        hallucinated: {
          DEFAULT: '#ef4444',
          dim: 'rgba(239,68,68,0.10)',
          border: 'rgba(239,68,68,0.20)',
          text: '#f87171',
        },
        mismatch: {
          DEFAULT: '#f97316',
          dim: 'rgba(249,115,22,0.10)',
          border: 'rgba(249,115,22,0.20)',
          text: '#fb923c',
        },
      },
      fontFamily: {
        sans: ['DM Sans', 'system-ui', '-apple-system', 'sans-serif'],
        display: ['DM Sans', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Courier New', 'monospace'],
      },
      fontSize: {
        '2xs': ['0.725rem', { lineHeight: '1.05rem' }],
        '3xs': ['0.6875rem', { lineHeight: '0.95rem' }],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.25rem',
      },
      boxShadow: {
        'card': '0 1px 3px rgba(0,0,0,0.3), 0 1px 2px rgba(0,0,0,0.2)',
        'card-hover': '0 4px 16px rgba(0,0,0,0.4)',
        'modal': '0 25px 50px rgba(0,0,0,0.7)',
        'ring-focus': '0 0 0 2px rgba(255,255,255,0.15)',
      },
      animation: {
        'slide-left': 'slideLeft 0.25s cubic-bezier(0.16,1,0.3,1) forwards',
        'slide-up': 'slideUp 0.22s cubic-bezier(0.16,1,0.3,1) forwards',
        'fade-in': 'fadeIn 0.18s ease-out forwards',
        'spin-slow': 'spin 1s linear infinite',
        'count-up': 'countUp 0.35s ease-out forwards',
        'shimmer': 'shimmer 1.6s infinite',
        'fill-bar': 'fillBar 0.7s cubic-bezier(0.4,0,0.2,1) forwards',
        'ring-fill': 'ringFill 0.9s cubic-bezier(0.4,0,0.2,1) forwards',
        'drawer-in': 'drawerIn 0.28s cubic-bezier(0.16,1,0.3,1) forwards',
      },
      transitionTimingFunction: {
        'spring': 'cubic-bezier(0.16, 1, 0.3, 1)',
      },
    },
  },
  plugins: [],
}
