/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: {
          DEFAULT: '#0B0F19', // Deep dark slate background
          card: '#151C2C',       // Rich card background
          glass: 'rgba(21, 28, 44, 0.7)',
        },
        primary: {
          50: '#F5F7FF',
          100: '#EBF0FF',
          200: '#D6E0FF',
          300: '#ADBEFF',
          400: '#7B93FF',
          500: '#4E6CFF', // Neon Blue
          600: '#3A52E0',
          700: '#2C3EB8',
          800: '#212E91',
          900: '#151D5C',
        },
        accent: {
          teal: '#00F2FE',   // Bright cyan/teal
          purple: '#9B51E0', // Electric violet
          rose: '#FF416C',   // Energetic rose red
        },
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        display: ['Outfit', 'sans-serif'],
      },
      boxShadow: {
        'neon-blue': '0 0 15px rgba(78, 108, 255, 0.4)',
        'neon-teal': '0 0 15px rgba(0, 242, 254, 0.4)',
        'neon-purple': '0 0 15px rgba(155, 81, 224, 0.4)',
        'glass': '0 8px 32px 0 rgba(0, 0, 0, 0.37)',
      },
      animation: {
        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-10px)' },
        }
      }
    },
  },
  plugins: [],
}
