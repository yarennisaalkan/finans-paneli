import type { Config } from 'tailwindcss'
import animate from 'tailwindcss-animate'

export default {
  content: ['./index.html', './src/**/*.{vue,ts}'],
  darkMode: ['selector', '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: 'var(--bg-primary)',
          card: 'var(--bg-card)',
          sidebar: 'var(--bg-sidebar)',
          hover: 'var(--bg-hover)',
        },
        text: {
          primary: 'var(--text-primary)',
          secondary: 'var(--text-secondary)',
          muted: 'var(--text-muted)',
          sidebar: {
            DEFAULT: 'var(--text-sidebar)',
            faint: 'var(--text-sidebar-faint)',
          },
        },
        accent: {
          DEFAULT: 'var(--accent)',
          hover: 'var(--accent-hover)',
          light: 'var(--accent-light)',
        },
        income: {
          DEFAULT: 'var(--income)',
          bg: 'var(--income-bg)',
        },
        expense: {
          DEFAULT: 'var(--expense)',
          bg: 'var(--expense-bg)',
        },
        warning: {
          DEFAULT: 'var(--warning)',
          bg: 'var(--warning-bg)',
        },
        info: 'var(--info)',
        border: {
          DEFAULT: 'var(--border)',
          strong: 'var(--border-strong)',
        },
        cat: {
          market: 'var(--cat-market)',
          fatura: 'var(--cat-fatura)',
          ulasim: 'var(--cat-ulasim)',
          yakit: 'var(--cat-yakit)',
          yemek: 'var(--cat-yemek)',
          eglence: 'var(--cat-eglence)',
          saglik: 'var(--cat-saglik)',
          egitim: 'var(--cat-egitim)',
          abonelik: 'var(--cat-abonelik)',
          ev: 'var(--cat-ev)',
          giyim: 'var(--cat-giyim)',
          gelir: 'var(--cat-gelir)',
          freelance: 'var(--cat-freelance)',
          yatirim: 'var(--cat-yatirim)',
        },
      },
    },
  },
  plugins: [animate],
} satisfies Config
