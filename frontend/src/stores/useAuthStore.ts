import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as authApi from '@/lib/api/auth'
import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  setTokens,
} from '@/lib/api/tokens'
import type { PasswordChangeInput, ProfileUpdateInput, User } from '@/lib/types/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const hasToken = ref<boolean>(getAccessToken() !== null)

  const isAuthenticated = computed(() => hasToken.value)

  function persistTokens(access: string, refresh: string, rememberMe: boolean): void {
    setTokens(access, refresh, rememberMe)
    hasToken.value = true
  }

  function reset(): void {
    clearTokens()
    hasToken.value = false
    user.value = null
  }

  async function login(
    email: string,
    password: string,
    rememberMe: boolean,
  ): Promise<void> {
    const tokens = await authApi.login(email, password, rememberMe)
    persistTokens(tokens.access_token, tokens.refresh_token, rememberMe)
    user.value = await authApi.me()
  }

  async function register(email: string, password: string): Promise<void> {
    await authApi.register(email, password)
  }

  async function logout(): Promise<void> {
    const refreshToken = getRefreshToken()
    if (refreshToken) {
      await authApi.logout(refreshToken).catch(() => undefined)
    }
    reset()
  }

  async function restoreSession(): Promise<void> {
    if (!getAccessToken()) return
    try {
      // client 401'de otomatik refresh dener; başarısızsa token temizlenir
      user.value = await authApi.me()
      hasToken.value = getAccessToken() !== null
    } catch {
      reset()
    }
  }

  async function updateProfile(input: ProfileUpdateInput): Promise<void> {
    user.value = await authApi.updateProfile(input)
  }

  async function changePassword(input: PasswordChangeInput): Promise<void> {
    await authApi.changePassword(input)
  }

  return {
    user,
    isAuthenticated,
    login,
    register,
    logout,
    restoreSession,
    updateProfile,
    changePassword,
  }
})
