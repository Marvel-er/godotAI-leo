import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        godot: {
          blue: '#478cbf',
          dark: '#25282e',
          darker: '#1a1d22',
          gray: '#333842',
          light: '#4a5160',
        }
      },
    },
  },
  plugins: [],
}
export default config
