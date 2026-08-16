import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  setTokens,
} from '@/lib/api/tokens'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
  }
}

// 401 alındığında refresh denenir; eşzamanlı isteklerde tek refresh yapılsın diye promise paylaşılır
let refreshPromise: Promise<boolean> | null = null

async function tryRefresh(): Promise<boolean> {
  const refreshToken = getRefreshToken()
  if (!refreshToken) return false

  const response = await fetch(`${API_BASE_URL}/api/auth/refresh`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  })

  if (!response.ok) {
    clearTokens()
    return false
  }

  const data = await response.json()
  setTokens(data.access_token, data.refresh_token)
  return true
}

interface RequestOptions extends RequestInit {
  auth?: boolean // true (varsayılan) ise Authorization header eklenir
}

export async function apiFetch<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { auth = true, ...init } = options

  const doFetch = (): Promise<Response> => {
    // FormData (dosya yükleme) için Content-Type ayarlamıyoruz — tarayıcı
    // multipart boundary'sini kendi ekler, elle "application/json" koyarsak istek bozulur.
    const isFormData = init.body instanceof FormData
    const headers: Record<string, string> = {
      ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
      ...(init.headers as Record<string, string>),
    }
    const token = getAccessToken()
    if (auth && token) {
      headers.Authorization = `Bearer ${token}`
    }
    return fetch(`${API_BASE_URL}${path}`, { ...init, headers })
  }

  let response = await doFetch()

  // Access token süresi dolmuşsa bir kez refresh dene, sonra isteği tekrarla
  if (response.status === 401 && auth && getRefreshToken()) {
    refreshPromise = refreshPromise ?? tryRefresh()
    const refreshed = await refreshPromise
    refreshPromise = null
    if (refreshed) {
      response = await doFetch()
    }
  }

  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new ApiError(response.status, body.detail || 'Bir hata oluştu')
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}
