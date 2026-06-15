/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'chat-bg': '#343541',
        'sidebar-bg': '#202123',
        'message-bg': '#444654',
        'hover-bg': '#2A2B32',
        'border-color': '#4E4F60',
        'text-primary': '#ECECF1',
        'text-secondary': '#C5C5D2',
        'accent': '#10A37F',
      }
    },
  },
  plugins: [],
}











