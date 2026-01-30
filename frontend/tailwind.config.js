/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        // Deep night theme - soft darkness, not pure black
        'night': {
          50: '#e8edf5',
          100: '#d1dbe9',
          200: '#a3b7d3',
          300: '#7593bd',
          400: '#476fa7',
          500: '#1a4b91',
          600: '#0f2847',
          700: '#0a1d33',
          800: '#08172a',
          900: '#050f1d',
          950: '#030a14',
        },
        // Forensic accent colors - muted and sophisticated
        'accept': {
          glow: '#34d399',
          base: '#10b981',
          dim: '#065f46',
        },
        'review': {
          glow: '#fbbf24',
          base: '#f59e0b',
          dim: '#78350f',
        },
        'reject': {
          glow: '#ef4444',
          base: '#dc2626',
          dim: '#7f1d1d',
        },
      },
      fontFamily: {
        sans: ['var(--font-inter)', 'system-ui', 'sans-serif'],
        mono: ['var(--font-jetbrains)', 'monospace'],
      },
      animation: {
        'gradient-drift': 'gradient-drift 20s ease infinite',
        'glow-pulse': 'glow-pulse 3s ease-in-out infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        'gradient-drift': {
          '0%, 100%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
        },
        'glow-pulse': {
          '0%, 100%': { opacity: '0.5' },
          '50%': { opacity: '1' },
        },
        'float': {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        },
      },
    },
  },
  plugins: [],
}
