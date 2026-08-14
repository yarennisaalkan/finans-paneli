import { computed, ref, type Ref } from 'vue'

/** Bir listedeki satırların tekli/toplu seçimini yönetir (checkbox tabanlı tablolar için). */
export function useBulkSelection<T extends { id: number }>(items: Ref<T[]>) {
  const selected = ref<Set<number>>(new Set())

  const allSelected = computed(
    () => items.value.length > 0 && selected.value.size === items.value.length,
  )

  function toggleAll(): void {
    selected.value = allSelected.value
      ? new Set()
      : new Set(items.value.map((i) => i.id))
  }

  function toggleOne(id: number): void {
    const next = new Set(selected.value)
    if (next.has(id)) next.delete(id)
    else next.add(id)
    selected.value = next
  }

  function clear(): void {
    selected.value = new Set()
  }

  return { selected, allSelected, toggleAll, toggleOne, clear }
}
