/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'app-bg': '#f5f7fb',
        'app-card': '#ffffff',
        'app-text-primary': '#1a1a2e',
        'app-text-secondary': '#6b7280',
        'app-accent': '#4f46e5',
        'app-accent-light': '#eef2ff',
        'app-success': '#10b981',
        'app-warning': '#f59e0b',
        'app-tag-blue': '#dbeafe',
        'app-tag-purple': '#ede9fe',
        'app-tag-green': '#d1fae5',
      },
      borderRadius: {
        'app': '20px',
        'app-lg': '28px',
        'app-sm': '14px',
      },
      boxShadow: {
        'app': '0 2px 12px rgba(0, 0, 0, 0.06)',
        'app-md': '0 4px 20px rgba(0, 0, 0, 0.08)',
      },
    },
  },
  plugins: [],
}
