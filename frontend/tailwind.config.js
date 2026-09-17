/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark base palette
        dark: {
          base: '#0a0d14',
          surface: '#111827',
          elevated: '#1a2235',
          card: '#1e2a3d',
          border: 'rgba(255,255,255,0.08)',
        },
        // Status colors (dark-mode optimized)
        verified: {
          DEFAULT: '#10b981',
          dim: 'rgba(16,185,129,0.12)',
          border: 'rgba(16,185,129,0.25)',
          text: '#34d399',
        },
        suspicious: {
          DEFAULT: '#f59e0b',
          dim: 'rgba(245,158,11,0.12)',
          border: 'rgba(245,158,11,0.25)',
          text: '#fbbf24',
        },
        hallucinated: {
          DEFAULT: '#f43f5e',
          dim: 'rgba(244,63,94,0.12)',
          border: 'rgba(244,63,94,0.25)',
          text: '#fb7185',
        },
        mismatch: {
          DEFAULT: '#f97316',
          dim: 'rgba(249,115,22,0.12)',
          border: 'rgba(249,115,22,0.25)',
          text: '#fb923c',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        display: ['Outfit', 'Inter', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      fontSize: {
        '2xs': ['0.65rem', { lineHeight: '1rem' }],
        '3xs': ['0.6rem', { lineHeight: '0.875rem' }],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.25rem',
        '4xl': '1.5rem',
      },
      boxShadow: {
        'glass': '0 8px 32px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.05)',
        'glow-blue': '0 0 30px rgba(59,130,246,0.2)',
        'glow-emerald': '0 0 25px rgba(16,185,129,0.15)',
        'glow-rose': '0 0 25px rgba(244,63,94,0.15)',
        'glow-amber': '0 0 25px rgba(245,158,11,0.15)',
        'card-dark': '0 4px 24px rgba(0,0,0,0.3)',
        'card-dark-hover': '0 8px 40px rgba(0,0,0,0.4)',
        'inner-glow': 'inset 0 1px 0 rgba(255,255,255,0.08)',
      },
      backdropBlur: {
        xs: '4px',
        sm: '8px',
        DEFAULT: '16px',
        lg: '24px',
        xl: '40px',
      },
      animation: {
        'slide-left': 'slideLeft 0.28s cubic-bezier(0.16,1,0.3,1) forwards',
        'slide-up': 'slideUp 0.24s ease-out forwards',
        'fade-in': 'fadeIn 0.2s ease-out forwards',
        'pulse-glow': 'pulseGlow 2s ease-in-out infinite',
        'float': 'float 3s ease-in-out infinite',
        'spin-slow': 'spin 1.2s linear infinite',
        'count-up': 'countUp 0.4s ease-out forwards',
        'shimmer': 'shimmer 1.5s infinite',
        'fill-bar': 'fillBar 0.8s cubic-bezier(0.4,0,0.2,1) forwards',
        'ring-fill': 'ringFill 1s cubic-bezier(0.4,0,0.2,1) forwards',
      },
    },
  },
  plugins: [],
}
