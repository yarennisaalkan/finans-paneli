import { apiFetch } from '@/lib/api/client'
import type { PasswordChangeInput, ProfileUpdateInput, TokenResponse, User } from '@/lib/types/auth'

export function register(email: string, password: string): Promise<User> {
  return apiFetch<User>('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
    auth: false,
  })
}

export function login(
  email: string,
  password: string,
  rememberMe: boolean,
): Promise<TokenResponse> {
  return apiFetch<TokenResponse>('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password, remember_me: rememberMe }),
    auth: false,
  })
}

export function logout(refreshToken: string): Promise<void> {
  return apiFetch<void>('/api/auth/logout', {
    method: 'POST',
    body: JSON.stringify({ refresh_token: refreshToken }),
    auth: false,
  })
}

export function me(): Promise<User> {
  return apiFetch<User>('/api/auth/me')
}

export function updateProfile(input: ProfileUpdateInput): Promise<User> {
  return apiFetch<User>('/api/auth/me', {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function changePassword(input: PasswordChangeInput): Promise<void> {
  return apiFetch<void>('/api/auth/change-password', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}
