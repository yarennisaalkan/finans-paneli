# Design Tokens

Renk paleti, spacing ve tipografi kararları. Gün 1'de bu dosyadan Tailwind config
ve global CSS'e taşınır.

**Palet güncellemesi:** Accent rengi indigo'dan **violet**'e çevrildi (profesyonel fintech
görünümü için). `--info` mavisi biraz koyulaştırıldı. Kaynak renk paleti büyük
ölçüde korundu, sadece accent tonu değişti.

---

## Tasarım İlkeleri

- **Anlam sabittir.** Kırmızı = gider/kayıp/aşım. Yeşil = gelir/kazanç/başarı. Hiçbir yerde bu anlam bozulmaz.
- **Kategori tutarlılığı.** Market turuncu ise takvimde de, pie chart'ta da, tabloda da turuncu. `--cat-*` variables ile garanti altına.
- **Sidebar her iki temada koyu kalır.** Tema geçişinde sidebar tutarlı görünür, kullanıcı navigasyonu kaybetmez.
- **Dark modda gölge yok, border var.** Light modda `box-shadow`, dark modda `--shadow: none`, yerine border kullan.
- **Renk körü uyumu.** Kırmızı-yeşil ayrımını sadece renge dayandırma. Gelir satırına ▲ ikonu, gider satırına ▼ ikonu ekle. Progress bar aşımında renk + "Aşıldı" metni birlikte.

---

## CSS Variables (Hazır Blok)

`frontend/src/styles/tokens.css` içine koyulur, `main.ts`'ten import edilir.

```css
:root {
  /* ── Light Tema (varsayılan) ── */
  --bg-primary: #F8FAFC;
  --bg-card: #FFFFFF;
  --bg-sidebar: #1E293B;
  --bg-hover: #F1F5F9;

  --text-primary: #0F172A;
  --text-secondary: #64748B;
  --text-muted: #94A3B8;
  --text-sidebar: #CBD5E1;

  /* Accent: Violet (fintech professional) */
  --accent: #7C3AED;
  --accent-hover: #6D28D9;
  --accent-light: #F3E8FF;

  --income: #10B981;
  --income-bg: #ECFDF5;
  --expense: #EF4444;
  --expense-bg: #FEF2F2;
  --warning: #F59E0B;
  --warning-bg: #FFFBEB;
  --info: #2563EB;

  --border: #E2E8F0;
  --border-strong: #CBD5E1;
  --shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

  /* ── Kategori Renkleri (her iki temada SABİT) ── */
  --cat-market: #F97316;
  --cat-fatura: #8B5CF6;
  --cat-ulasim: #3B82F6;
  --cat-yakit: #6B7280;
  --cat-yemek: #EAB308;
  --cat-eglence: #EC4899;
  --cat-saglik: #14B8A6;
  --cat-egitim: #6366F1;
  --cat-abonelik: #F43F5E;
  --cat-ev: #84CC16;
  --cat-giyim: #A855F7;
  --cat-gelir: #10B981;
  --cat-freelance: #0EA5E9;
  --cat-yatirim: #F59E0B;
}

[data-theme="dark"] {
  --bg-primary: #0F1923;
  --bg-card: #1A2535;
  --bg-sidebar: #111827;
  --bg-hover: #243044;

  --text-primary: #F1F5F9;
  --text-secondary: #94A3B8;
  --text-muted: #475569;
  --text-sidebar: #94A3B8;

  /* Accent: Violet (koyu tema için açık ton) */
  --accent: #A78BFA;
  --accent-hover: #8B5CF6;
  --accent-light: #2E1065;

  --income: #34D399;
  --income-bg: #064E3B;
  --expense: #F87171;
  --expense-bg: #450A0A;
  --warning: #FCD34D;
  --warning-bg: #451A03;
  --info: #60A5FA;

  --border: #1E293B;
  --border-strong: #334155;
  --shadow: none;

  /* Kategori renkleri değişmez, üstteki :root'tan miras alır */
}
```

---

## Tema Toggle

```typescript
// frontend/src/lib/utils/theme.ts
export function toggleTheme(): 'light' | 'dark' {
  const current = document.documentElement.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
  return next;
}

export function initTheme(): void {
  const saved = (localStorage.getItem('theme') as 'light' | 'dark') || 'light';
  document.documentElement.setAttribute('data-theme', saved);
}
```

`main.ts` içinde `initTheme()` çağrılır, uygulama başlarken kayıtlı temayı yükler.

---

## Tailwind Config Uyumu

`tailwind.config.ts` içinde CSS variables'a köprü kur:

```typescript
import type { Config } from 'tailwindcss'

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
          sidebar: 'var(--text-sidebar)',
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
} satisfies Config
```

Kullanım: `<div class="bg-bg-card text-text-primary">` veya CSS variable ile direkt: `<div style="background: var(--bg-card)">`.

---

## Kategori — Kod Eşleme

```typescript
// frontend/src/lib/types/category.ts
export type CategorySlug =
  | 'market' | 'fatura' | 'ulasim' | 'yakit' | 'yemek'
  | 'eglence' | 'saglik' | 'egitim' | 'abonelik' | 'ev' | 'giyim'
  | 'gelir' | 'freelance' | 'yatirim';

export const CATEGORY_COLORS: Record<CategorySlug, string> = {
  market: '#F97316',
  fatura: '#8B5CF6',
  ulasim: '#3B82F6',
  yakit: '#6B7280',
  yemek: '#EAB308',
  eglence: '#EC4899',
  saglik: '#14B8A6',
  egitim: '#6366F1',
  abonelik: '#F43F5E',
  ev: '#84CC16',
  giyim: '#A855F7',
  gelir: '#10B981',
  freelance: '#0EA5E9',
  yatirim: '#F59E0B',
};
```

Bu map vue-echarts'a color option olarak geçilir, hem CSS'te hem grafiklerde aynı renk kullanılır.

---

## Tipografi Hiyerarşisi

- **Başlık:** `--text-primary`, `font-weight: 600`
- **Gövde:** `--text-secondary`, `font-weight: 400`
- **Etiket/placeholder:** `--text-muted`
- **Font family:** Inter veya sistem sans-serif — `font-family: 'Inter', ui-sans-serif, system-ui, sans-serif;`

Dark modda `--text-muted` çok soluk kalabilir; kontrast oranını Chrome DevTools'ta kontrol et (WCAG AA ≥ 4.5:1).

---

## Aksan Rengi — Nerede Kullanılır

Buton (primary), aktif menü item'ı, progress bar dolumu, link hover, badge, focus ring.

Her yere violet sürme — sadece etkileşim noktalarında. "Aksan enflasyonu" olursa dikkat çekmez.

---

## Renk Kararının Gerekçesi

- **Neden violet accent?** Indigo (#6366F1) 2024-2025 SaaS default rengi haline geldi (Ant Design Pro, Linear, Vercel). "Generic" duruyor. Violet (#7C3AED) modern fintech'lerde (Copilot Money, Monarch Money) tercih ediliyor — karakter sahibi ama ciddi.
- **Neden --cat-egitim indigo kaldı?** Kategori renkleri orijinal paletten korundu. Accent violet olunca `--cat-egitim` (indigo) ile ayrım netleşir.
- **Neden --info koyulaştırıldı (#2563EB)?** Orijinal #3B82F6 hem `--info` hem `--cat-ulasim` olarak kullanılıyordu. Info bir ton koyulaştırıldı, grafik legend'inde ambigüite azaldı.
