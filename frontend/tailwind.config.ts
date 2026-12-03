import type { Config } from 'tailwindcss'

// Token lấy nguyên từ tailwind config trong frontend/stitch_ui/*/code.html (smartojt_design_system.md)
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        'surface-canvas': '#FFFCF9', 'surface-app': '#FAFAFA', surface: '#FFFFFF', 'surface-subtle': '#F6F7F9',
        'on-surface': '#17141F', 'on-surface-body': '#1F2937', 'on-surface-secondary': '#4B5563', 'on-surface-muted': '#6B7280',
        'border-warm': '#ECE4DC', 'border-hairline': '#E7E9EE', 'border-steel': '#D8DCE3',
        'fpt-orange': '#F37021', 'fpt-orange-soft': '#F7863B', primary: '#C2410C', 'on-primary': '#FFFFFF',
        'primary-tint': '#FFF4EC', 'on-primary-tint': '#C2410C', 'primary-peach': '#FFEADB', 'primary-border': '#FFD9BF',
        'fpt-blue': '#0B5FB0', 'fpt-green': '#1F9D48',
        success: '#15803D', 'success-bg': '#ECFDF3', 'success-border': '#BBF0CF',
        warning: '#92400E', 'warning-bg': '#FFFBEB', 'warning-border': '#FDE68A',
        error: '#B42318', 'error-bg': '#FEF3F2', 'error-border': '#FECDCA',
        info: '#2563EB', 'info-bg': '#F1F6FF', 'info-border': '#DBE7FF',
      },
      borderRadius: { sm: '6px', DEFAULT: '10px', md: '14px', lg: '16px', xl: '20px', full: '9999px' },
      spacing: { 'gutter-xs': '4px', 'gutter-sm': '8px', 'gutter-md': '16px', 'gutter-lg': '24px', 'gutter-xl': '32px', section: '48px', 'page-margin': '20px' },
      fontFamily: {
        display: ['Arimo', 'Arial', 'sans-serif'], headline: ['Arimo', 'Arial', 'sans-serif'],
        body: ['Arimo', 'Arial', 'sans-serif'], label: ['Arimo', 'Arial', 'sans-serif'],
        mono: ['Cousine', '"Courier New"', 'monospace'],
      },
      fontSize: {
        'display-lg': ['28px', { lineHeight: '34px', letterSpacing: '-0.015em', fontWeight: '700' }],
        'headline-lg': ['24px', { lineHeight: '30px', letterSpacing: '-0.015em', fontWeight: '700' }],
        'headline-md': ['20px', { lineHeight: '26px', fontWeight: '700' }],
        'headline-sm': ['16px', { lineHeight: '22px', fontWeight: '700' }],
        'body-lg': ['15px', { lineHeight: '22px', fontWeight: '400' }],
        'body-md': ['14px', { lineHeight: '20px', fontWeight: '400' }],
        'label-lg': ['14px', { lineHeight: '20px', fontWeight: '700' }],
        'label-md': ['13px', { lineHeight: '18px', fontWeight: '700' }],
        'label-sm': ['12px', { lineHeight: '16px', letterSpacing: '0.04em', fontWeight: '700' }],
        'mono-sm': ['12px', { lineHeight: '16px', fontWeight: '400' }],
      },
      transitionDuration: { 'state-change': '150ms', 'surface-enter': '200ms' },
      transitionTimingFunction: { 'state-change': 'cubic-bezier(0.22, 1, 0.36, 1)', 'surface-enter': 'cubic-bezier(0.22, 1, 0.36, 1)' },
      boxShadow: { card: '0 1px 2px rgba(16,24,40,0.04), 0 8px 24px -6px rgba(16,24,40,0.06)', cta: '0 4px 12px -4px rgba(243,112,33,0.45)' },
    },
  },
  plugins: [],
} satisfies Config
