import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as cardsApi from '@/lib/api/cards'
import type { Card, CardCreateInput, CardUpdateInput } from '@/lib/types/card'

export const useCardsStore = defineStore('cards', () => {
  const cards = ref<Card[]>([])
  const loading = ref(false)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      cards.value = await cardsApi.listCards()
    } finally {
      loading.value = false
    }
  }

  async function create(input: CardCreateInput): Promise<void> {
    await cardsApi.createCard(input)
    await fetch()
  }

  async function update(id: number, input: CardUpdateInput): Promise<void> {
    await cardsApi.updateCard(id, input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await cardsApi.deleteCard(id)
    await fetch()
  }

  return { cards, loading, fetch, create, update, remove }
})
