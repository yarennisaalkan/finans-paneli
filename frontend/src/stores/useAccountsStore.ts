import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as accountsApi from '@/lib/api/accounts'
import type {
  Account,
  AccountCreateInput,
  AccountUpdateInput,
} from '@/lib/types/account'

export const useAccountsStore = defineStore('accounts', () => {
  const accounts = ref<Account[]>([])
  const loading = ref(false)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      accounts.value = await accountsApi.listAccounts()
    } finally {
      loading.value = false
    }
  }

  async function create(input: AccountCreateInput): Promise<void> {
    await accountsApi.createAccount(input)
    await fetch()
  }

  async function update(id: number, input: AccountUpdateInput): Promise<void> {
    await accountsApi.updateAccount(id, input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await accountsApi.deleteAccount(id)
    await fetch()
  }

  return { accounts, loading, fetch, create, update, remove }
})
