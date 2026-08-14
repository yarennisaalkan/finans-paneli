import { apiFetch } from '@/lib/api/client'
import type {
  Subscription,
  SubscriptionCreateInput,
  SubscriptionUpdateInput,
} from '@/lib/types/subscription'

export function listSubscriptions(): Promise<Subscription[]> {
  return apiFetch<Subscription[]>('/api/subscriptions')
}

export function createSubscription(
  input: SubscriptionCreateInput,
): Promise<Subscription> {
  return apiFetch<Subscription>('/api/subscriptions', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateSubscription(
  id: number,
  input: SubscriptionUpdateInput,
): Promise<Subscription> {
  return apiFetch<Subscription>(`/api/subscriptions/${id}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deleteSubscription(id: number): Promise<void> {
  return apiFetch<void>(`/api/subscriptions/${id}`, { method: 'DELETE' })
}
