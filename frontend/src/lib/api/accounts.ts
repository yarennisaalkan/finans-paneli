import { apiFetch } from '@/lib/api/client'
import type {
  Account,
  AccountCreateInput,
  AccountUpdateInput,
} from '@/lib/types/account'

export function listAccounts(): Promise<Account[]> {
  return apiFetch<Account[]>('/api/accounts')
}

export function createAccount(input: AccountCreateInput): Promise<Account> {
  return apiFetch<Account>('/api/accounts', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateAccount(
  id: number,
  input: AccountUpdateInput,
): Promise<Account> {
  return apiFetch<Account>(`/api/accounts/${id}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deleteAccount(id: number): Promise<void> {
  return apiFetch<void>(`/api/accounts/${id}`, { method: 'DELETE' })
}
