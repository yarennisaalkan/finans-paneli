export interface User {
  id: number
  email: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}
