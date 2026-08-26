import { getLocale } from '@/i18n'
import type { Transaction } from '@/lib/types/transaction'

const TR_MONTHS = [
  'Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz',
  'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara',
]
const EN_MONTHS = [
  'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
]

export interface CalendarMonth {
  month: string // "YYYY-MM"
  label: string // "Eyl 2026"
  total: number
}

/** Taksit çocuklarını (installment_no dolu) tarihe göre aylık toplar; bugünden `monthsAhead` ay ileriye kadar. */
export function installmentCalendar(
  transactions: Transaction[],
  monthsAhead = 12,
): CalendarMonth[] {
  const children = transactions.filter((t) => t.installment_no !== null)
  const buckets = new Map<string, number>()

  for (const t of children) {
    const key = t.date.slice(0, 7)
    buckets.set(key, (buckets.get(key) ?? 0) + Number(t.amount))
  }

  const monthNames = getLocale() === 'en' ? EN_MONTHS : TR_MONTHS
  const now = new Date()
  const months: CalendarMonth[] = []
  for (let i = 0; i < monthsAhead; i++) {
    const d = new Date(now.getFullYear(), now.getMonth() + i, 1)
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
    months.push({
      month: key,
      label: `${monthNames[d.getMonth()]} ${d.getFullYear()}`,
      total: buckets.get(key) ?? 0,
    })
  }
  return months
}

export interface ActiveInstallment {
  parentId: number
  label: string
  totalAmount: number
  installmentCount: number
  paidCount: number
  remainingCount: number
  monthlyAmount: number
}

/** Devam eden taksitli alışverişleri parent bazında gruplar, ödenen/kalan taksit sayısını hesaplar. */
export function activeInstallmentGroups(
  transactions: Transaction[],
  today = new Date(),
): ActiveInstallment[] {
  const todayStr = today.toISOString().slice(0, 10)
  const groups = new Map<number, Transaction[]>()

  for (const t of transactions) {
    if (t.installment_parent_id === null) continue
    const list = groups.get(t.installment_parent_id) ?? []
    list.push(t)
    groups.set(t.installment_parent_id, list)
  }

  const result: ActiveInstallment[] = []
  for (const [parentId, children] of groups) {
    const sorted = [...children].sort((a, b) => (a.installment_no ?? 0) - (b.installment_no ?? 0))
    const paidCount = sorted.filter((t) => t.date <= todayStr).length
    const totalAmount = sorted.reduce((sum, t) => sum + Number(t.amount), 0)
    const rawLabel = sorted[0]?.note ?? ''
    const label = rawLabel.replace(/\s*\(\d+\/\d+\)\s*$/, '')

    result.push({
      parentId,
      label,
      totalAmount,
      installmentCount: sorted.length,
      paidCount,
      remainingCount: sorted.length - paidCount,
      monthlyAmount: Number(sorted[0]?.amount ?? 0),
    })
  }

  return result.sort((a, b) => a.label.localeCompare(b.label))
}
