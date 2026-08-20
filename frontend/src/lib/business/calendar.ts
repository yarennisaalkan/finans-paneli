import type { Transaction } from '@/lib/types/transaction'

export const TR_WEEKDAYS_SHORT = ['Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz']

export interface CalendarDay {
  date: string // YYYY-MM-DD
  dayNumber: number
  inCurrentMonth: boolean
  isToday: boolean
  transactions: Transaction[]
  totalIncome: number
  totalExpense: number
}

function toDateStr(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

// Gerçek para hareketi olmayan/çift saymaya yol açan satırlar hariç
// (transfer bacakları, taksit parent'ları — TransactionsView'daki filtrelerle tutarlı)
function calendarRelevant(t: Transaction): boolean {
  return t.transfer_group_id === null && t.installment_count === null
}

/** Ayın takvim ızgarası için gereken tarih aralığı (Pazartesi başlangıçlı, dolgu günler dahil). */
export function gridDateRange(year: number, month: number): { start: string; end: string } {
  const firstOfMonth = new Date(year, month - 1, 1)
  const firstWeekday = (firstOfMonth.getDay() + 6) % 7 // 0=Pzt..6=Paz
  const daysInMonth = new Date(year, month, 0).getDate()
  const totalCells = firstWeekday + daysInMonth
  const weeksCount = Math.ceil(totalCells / 7)

  const start = new Date(year, month - 1, 1 - firstWeekday)
  const end = new Date(start)
  end.setDate(start.getDate() + weeksCount * 7 - 1)

  return { start: toDateStr(start), end: toDateStr(end) }
}

/** Ay ızgarasını hafta hafta (7 sütun) üretir, her günün o güne ait işlemlerini gruplar. */
export function monthGrid(
  year: number,
  month: number,
  transactions: Transaction[],
  today = new Date(),
): CalendarDay[][] {
  const relevant = transactions.filter(calendarRelevant)
  const byDay = new Map<string, Transaction[]>()
  for (const t of relevant) {
    const list = byDay.get(t.date) ?? []
    list.push(t)
    byDay.set(t.date, list)
  }

  const { start } = gridDateRange(year, month)
  const [sy, sm, sd] = start.split('-').map(Number)
  const cursor = new Date(sy, sm - 1, sd)
  const todayStr = toDateStr(today)

  const firstOfMonth = new Date(year, month - 1, 1)
  const firstWeekday = (firstOfMonth.getDay() + 6) % 7
  const daysInMonth = new Date(year, month, 0).getDate()
  const weeksCount = Math.ceil((firstWeekday + daysInMonth) / 7)

  const weeks: CalendarDay[][] = []
  for (let w = 0; w < weeksCount; w++) {
    const week: CalendarDay[] = []
    for (let d = 0; d < 7; d++) {
      const dateStr = toDateStr(cursor)
      const dayTxs = byDay.get(dateStr) ?? []
      week.push({
        date: dateStr,
        dayNumber: cursor.getDate(),
        inCurrentMonth: cursor.getMonth() === month - 1,
        isToday: dateStr === todayStr,
        transactions: dayTxs,
        totalIncome: dayTxs.filter((t) => t.type === 'income').reduce((s, t) => s + Number(t.amount), 0),
        totalExpense: dayTxs.filter((t) => t.type === 'expense').reduce((s, t) => s + Number(t.amount), 0),
      })
      cursor.setDate(cursor.getDate() + 1)
    }
    weeks.push(week)
  }
  return weeks
}

/** Bir günün işlemlerindeki benzersiz kategori renklerini döndürür (nokta göstergeleri için). */
export function dayCategoryDots(day: CalendarDay): { color: string; name: string }[] {
  const seen = new Map<string, { color: string; name: string }>()
  for (const t of day.transactions) {
    if (!t.category) continue
    if (!seen.has(t.category.id.toString())) {
      seen.set(t.category.id.toString(), { color: t.category.color, name: t.category.name })
    }
  }
  return [...seen.values()]
}
