import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as subscriptionsApi from '@/lib/api/subscriptions'
import type {
  Subscription,
  SubscriptionCreateInput,
  SubscriptionUpdateInput,
} from '@/lib/types/subscription'

export const useSubscriptionsStore = defineStore('subscriptions', () => {
  const subscriptions = ref<Subscription[]>([])
  const loading = ref(false)

  const totalAnnualCost = computed(() =>
    subscriptions.value
      .filter((s) => s.is_active)
      .reduce((sum, s) => sum + Number(s.annual_cost), 0),
  )

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      subscriptions.value = await subscriptionsApi.listSubscriptions()
    } finally {
      loading.value = false
    }
  }

  async function create(input: SubscriptionCreateInput): Promise<void> {
    await subscriptionsApi.createSubscription(input)
    await fetch()
  }

  async function update(id: number, input: SubscriptionUpdateInput): Promise<void> {
    await subscriptionsApi.updateSubscription(id, input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await subscriptionsApi.deleteSubscription(id)
    await fetch()
  }

  return { subscriptions, loading, totalAnnualCost, fetch, create, update, remove }
})
