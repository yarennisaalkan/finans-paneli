import { getLocale } from '@/i18n'
import type { Transaction, TransactionType } from '@/lib/types/transaction'

// Gerçek gelir/gider — transfer bacakları ve kart ödemeleri hariç (ikisi de
// para hareketi ama "gelir/gider" semantiğinde değil, bkz. PLAN.md)
function realOnly(txs: Transaction[], type: TransactionType): Transaction[] {
  return txs.filter(
    (t) => t.type === type && t.transfer_group_id === null && t.card_payment_id === null,
  )
}

export interface MonthlyPoint {
  month: string // "YYYY-MM"
  label: string // "Oca", "Şub" ...
  total: number
}

const TR_MONTHS = [
  'Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz',
  'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara',
]
const EN_MONTHS = [
  'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
]

/** Son `count` ay için verilen türün aylık toplamı (bugünden geriye). */
export function monthlyTotals(
  txs: Transaction[],
  type: TransactionType,
  count = 6,
): MonthlyPoint[] {
  const now = new Date()
  const points: MonthlyPoint[] = []
  const buckets = new Map<string, number>()

  for (const t of realOnly(txs, type)) {
    const key = t.date.slice(0, 7) // YYYY-MM
    buckets.set(key, (buckets.get(key) ?? 0) + Number(t.amount))
  }

  const months = getLocale() === 'en' ? EN_MONTHS : TR_MONTHS
  for (let i = count - 1; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1)
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
    points.push({
      month: key,
      label: months[d.getMonth()],
      total: buckets.get(key) ?? 0,
    })
  }
  return points
}

export interface CategorySlice {
  name: string
  value: number
  color: string
}

/** Kategoriye göre dağılım (pie için). Kategorisizler "Diğer"e toplanır. */
export function categoryDistribution(
  txs: Transaction[],
  type: TransactionType,
): CategorySlice[] {
  const map = new Map<string, CategorySlice>()

  for (const t of realOnly(txs, type)) {
    const name = t.category?.name ?? 'Kategorisiz'
    const color = t.category?.color ?? '#94A3B8'
    const existing = map.get(name)
    if (existing) {
      existing.value += Number(t.amount)
    } else {
      map.set(name, { name, value: Number(t.amount), color })
    }
  }

  return [...map.values()].sort((a, b) => b.value - a.value)
}

/** Verilen türün toplamı (transfer hariç). */
export function sumByType(txs: Transaction[], type: TransactionType): number {
  return realOnly(txs, type).reduce((sum, t) => sum + Number(t.amount), 0)
}

/** İşlemlerde geçen ayları ("YYYY-MM") yeniden eskiye sıralı, tekrarsız döndürür. */
export function availableMonths(txs: Transaction[]): string[] {
  const set = new Set(txs.map((t) => t.date.slice(0, 7)))
  return [...set].sort().reverse()
}

/** Belirtilen aya ("YYYY-MM") ait işlemleri filtreler. */
export function filterByMonth(txs: Transaction[], month: string): Transaction[] {
  return txs.filter((t) => t.date.slice(0, 7) === month)
}
