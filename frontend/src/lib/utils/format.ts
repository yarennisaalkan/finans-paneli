// Para ve tarih formatlama — locale'e göre değişir (TR: 1.234,56 ₺ / EN: ₺1,234.56).
// Para birimi her zaman TRY kalır (bu bir Türkiye finans uygulaması), sadece
// gösterim biçimi (binlik/ondalık ayracı, sembol konumu) locale'e göre değişir.

import { getLocale } from '@/i18n'

function intlLocale(): string {
  return getLocale() === 'en' ? 'en-US' : 'tr-TR'
}

/** "1234.56" veya 1234.56 → "1.234,56 ₺" (TR) / "₺1,234.56" (EN)
 *
 * Para birimi kodu (Intl style:'currency') yerine ₺ sembolünü elle
 * ekliyoruz — en-US locale'inde Intl'nin TRY için otomatik seçtiği gösterim
 * "TRY" koduna düşüyor (ICU'da ₺ sadece tr-TR'ye bağlı), istenen format bu değil.
 */
export function formatMoney(value: string | number): string {
  const num = typeof value === 'string' ? Number(value) : value
  const safe = Number.isNaN(num) ? 0 : num
  const numberPart = new Intl.NumberFormat(intlLocale(), {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(safe)
  return getLocale() === 'en' ? `₺${numberPart}` : `${numberPart} ₺`
}

/** "2026-08-10" → "10.08.2026" (TR) / "08/10/2026" (EN) */
export function formatDate(iso: string): string {
  // YYYY-MM-DD'yi yerel saat kaymasından etkilenmeden parçala
  const [year, month, day] = iso.split('-').map(Number)
  return new Intl.DateTimeFormat(intlLocale(), {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }).format(new Date(year, month - 1, day))
}

const TR_MONTHS_LONG = [
  'Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran',
  'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık',
]
const EN_MONTHS_LONG = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
]

/** "2026-08" → "Ağustos 2026" (TR) / "August 2026" (EN) */
export function formatMonth(yearMonth: string): string {
  const [year, month] = yearMonth.split('-').map(Number)
  const months = getLocale() === 'en' ? EN_MONTHS_LONG : TR_MONTHS_LONG
  return `${months[month - 1]} ${year}`
}

/** Bugünün tarihini YYYY-MM-DD olarak döndürür (input default'ları için) */
export function todayISO(): string {
  const now = new Date()
  const y = now.getFullYear()
  const m = String(now.getMonth() + 1).padStart(2, '0')
  const d = String(now.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}
