import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as authApi from '@/lib/api/auth'
import type { User } from '@/lib/types/auth'

const ACCESS_TOKEN_KEY = 'access_token'
const REFRESH_TOKEN_KEY = 'refresh_token'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(localStorage.getItem(ACCESS_TOKEN_KEY))
  const refreshToken = ref<string | null>(localStorage.getItem(REFRESH_TOKEN_KEY))

  const isAuthenticated = computed(() => accessToken.value !== null)

  function setTokens(access: string, refresh: string): void {
    accessToken.value = access
    refreshToken.value = refresh
    localStorage.setItem(ACCESS_TOKEN_KEY, access)
    localStorage.setItem(REFRESH_TOKEN_KEY, refresh)
  }

  function clearTokens(): void {
    accessToken.value = null
    refreshToken.value = null
    user.value = null
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  }

  async function login(
    email: string,
    password: string,
    rememberMe: boolean,
  ): Promise<void> {
    const tokens = await authApi.login(email, password, rememberMe)
    setTokens(tokens.access_token, tokens.refresh_token)
    user.value = await authApi.me(tokens.access_token)
  }

  async function register(email: string, password: string): Promise<void> {
    await authApi.register(email, password)
  }

  async function logout(): Promise<void> {
    if (refreshToken.value) {
      await authApi.logout(refreshToken.value).catch(() => undefined)
    }
    clearTokens()
  }

  async function restoreSession(): Promise<void> {
    if (!accessToken.value) return
    try {
      user.value = await authApi.me(accessToken.value)
    } catch {
      if (refreshToken.value) {
        try {
          const tokens = await authApi.refresh(refreshToken.value)
          setTokens(tokens.access_token, tokens.refresh_token)
          user.value = await authApi.me(tokens.access_token)
          return
        } catch {
          // refresh de başarısız oldu, oturumu temizle
        }
      }
      clearTokens()
    }
  }

  return {
    user,
    accessToken,
    refreshToken,
    isAuthenticated,
    login,
    register,
    logout,
    restoreSession,
    setTokens,
    clearTokens,
  }
})
