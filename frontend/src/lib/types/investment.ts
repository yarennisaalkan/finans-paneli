export type AssetType = 'gold' | 'usd' | 'eur' | 'bitcoin'

export const ASSET_LABELS: Record<AssetType, string> = {
  gold: 'Altın (gram)',
  usd: 'Dolar',
  eur: 'Euro',
  bitcoin: 'Bitcoin',
}

export interface Investment {
  id: number
  asset_type: AssetType
  asset_label: string
  quantity: string
  avg_cost: string
  current_price: string
  market_value: string
  unrealized_pnl: string
  realized_pnl: string
}

export interface InvestmentCreateInput {
  asset_type: AssetType
}

export type InvestmentTxType = 'buy' | 'sell'

export interface InvestmentTransaction {
  id: number
  type: InvestmentTxType
  quantity: string
  price_per_unit: string
  date: string
  account_id: number
}

export interface InvestmentTransactionCreateInput {
  type: InvestmentTxType
  quantity: number
  price_per_unit: number
  date: string
  account_id: number
}

export interface PriceInfo {
  asset_type: AssetType
  asset_label: string
  price_try: string
  fetched_at: string | null
}
