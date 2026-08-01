/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // RoadSense AI brand colors
        brand: {
          50:  "#eff6ff",
          500: "#3b82f6",
          600: "#2563eb",
          900: "#1e3a8a",
        },
        severity: {
          emergency: "#7f1d1d",
          critical:  "#dc2626",
          high:      "#ea580c",
          moderate:  "#ca8a04",
          low:       "#16a34a",
          monitor:   "#6b7280",
        },
      },
    },
  },
  plugins: [],
};
