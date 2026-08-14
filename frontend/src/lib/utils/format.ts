// Türkiye'ye özgü para ve tarih formatlama.

const currencyFormatter = new Intl.NumberFormat('tr-TR', {
  style: 'currency',
  currency: 'TRY',
  minimumFractionDigits: 2,
})

const dateFormatter = new Intl.DateTimeFormat('tr-TR', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
})

/** "1234.56" veya 1234.56 → "1.234,56 ₺" */
export function formatMoney(value: string | number): string {
  const num = typeof value === 'string' ? Number(value) : value
  if (Number.isNaN(num)) return currencyFormatter.format(0)
  return currencyFormatter.format(num)
}

/** "2026-08-10" → "10.08.2026" */
export function formatDate(iso: string): string {
  // YYYY-MM-DD'yi yerel saat kaymasından etkilenmeden parçala
  const [year, month, day] = iso.split('-').map(Number)
  return dateFormatter.format(new Date(year, month - 1, day))
}

const TR_MONTHS_LONG = [
  'Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran',
  'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık',
]

/** "2026-08" → "Ağustos 2026" */
export function formatMonth(yearMonth: string): string {
  const [year, month] = yearMonth.split('-').map(Number)
  return `${TR_MONTHS_LONG[month - 1]} ${year}`
}

/** Bugünün tarihini YYYY-MM-DD olarak döndürür (input default'ları için) */
export function todayISO(): string {
  const now = new Date()
  const y = now.getFullYear()
  const m = String(now.getMonth() + 1).padStart(2, '0')
  const d = String(now.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}
