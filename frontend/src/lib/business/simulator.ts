// "Pahalıya mı Çıkacak?" simülatörü — Peşin vs Taksitli alım karşılaştırması.
//
// Model: Peşin alan kişi `cashPrice`'ı bugün harcar, elinde nakit kalmaz.
// Taksitle alan kişi `cashPrice` kadar parayı elinde tutup yatırıma koyar,
// her ay bir taksit kadarını çekip öder (azalan bakiye üzerinden getiri
// işler). N ay sonunda taksitler biter; elde kalan bakiye = taksitli almanın
// peşine göre parasal kazancı/kaybı (pozitifse taksitli daha avantajlı).
//
// Sabit oranlar sadece SENARYOLARI karşılaştırmak için başlangıç varsayımı —
// gerçek piyasa tahmini değil, kullanıcı slider'la değiştirebilir.

export const DEFAULT_ANNUAL_RATES: Record<ScenarioKey, number> = {
  gold: 0.2, // altın (TL bazında ortalama getiri varsayımı)
  fund: 0.35, // yatırım fonu
  deposit: 0.45, // TL mevduat faizi
  debtPayoff: 0.65, // kredi kartı/borç faiz oranı (borcu erken kapamanın "getirisi")
}

export const DEFAULT_ANNUAL_INFLATION = 0.5 // TÜFE ortalama varsayımı

export type ScenarioKey = 'gold' | 'fund' | 'deposit' | 'debtPayoff'

export const SCENARIO_LABELS: Record<ScenarioKey, string> = {
  gold: 'Altın',
  fund: 'Yatırım Fonu',
  deposit: 'Mevduat',
  debtPayoff: 'Borç Kapama',
}

export const SCENARIO_COLORS: Record<ScenarioKey, string> = {
  gold: '#F59E0B',
  fund: '#7C3AED',
  deposit: '#10B981',
  debtPayoff: '#3B82F6',
}

export interface SimulatorInput {
  cashPrice: number
  installmentTotalPrice: number
  installmentCount: number
  annualRates: Record<ScenarioKey, number>
  annualInflation: number
}

export interface MonthlyBalance {
  month: number
  balanceNominal: number
  balanceReal: number
}

export interface ScenarioResult {
  key: ScenarioKey
  label: string
  monthly: MonthlyBalance[]
  finalNominal: number
  finalReal: number
}

function monthlyRateFromAnnual(annualRate: number): number {
  return (1 + annualRate) ** (1 / 12) - 1
}

function deflate(nominal: number, annualInflation: number, months: number): number {
  return nominal / (1 + annualInflation) ** (months / 12)
}

export function simulateScenario(key: ScenarioKey, input: SimulatorInput): ScenarioResult {
  const { cashPrice, installmentTotalPrice, installmentCount, annualRates, annualInflation } = input
  const monthlyInstallment = installmentCount > 0 ? installmentTotalPrice / installmentCount : 0
  const monthlyRate = monthlyRateFromAnnual(annualRates[key])

  let balance = cashPrice
  const monthly: MonthlyBalance[] = [{ month: 0, balanceNominal: balance, balanceReal: balance }]

  for (let m = 1; m <= installmentCount; m++) {
    balance = balance * (1 + monthlyRate) - monthlyInstallment
    monthly.push({
      month: m,
      balanceNominal: balance,
      balanceReal: deflate(balance, annualInflation, m),
    })
  }

  const final = monthly[monthly.length - 1]
  return {
    key,
    label: SCENARIO_LABELS[key],
    monthly,
    finalNominal: final.balanceNominal,
    finalReal: final.balanceReal,
  }
}

export function simulateAllScenarios(input: SimulatorInput): ScenarioResult[] {
  return (Object.keys(input.annualRates) as ScenarioKey[]).map((key) => simulateScenario(key, input))
}
