export interface User {
  id: number
  email: string
  name: string | null
  currency: string
}

export interface ProfileUpdateInput {
  name?: string | null
  currency?: string
}

export interface PasswordChangeInput {
  current_password: string
  new_password: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}
