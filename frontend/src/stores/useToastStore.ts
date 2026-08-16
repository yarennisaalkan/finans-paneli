import { defineStore } from 'pinia'
import { ref } from 'vue'

export type ToastKind = 'success' | 'error' | 'info'

export interface Toast {
  id: number
  kind: ToastKind
  message: string
}

let nextId = 1

export const useToastStore = defineStore('toast', () => {
  const toasts = ref<Toast[]>([])

  function push(message: string, kind: ToastKind = 'info', durationMs = 4000): void {
    const id = nextId++
    toasts.value.push({ id, kind, message })
    setTimeout(() => dismiss(id), durationMs)
  }

  function dismiss(id: number): void {
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }

  function success(message: string): void {
    push(message, 'success')
  }
  function error(message: string): void {
    push(message, 'error')
  }
  function info(message: string): void {
    push(message, 'info')
  }

  return { toasts, push, dismiss, success, error, info }
})
