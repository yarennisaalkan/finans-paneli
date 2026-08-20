// Token saklama tek yerde — hem API client hem auth store buradan okur/yazar.
//
// "Beni hatırla" işaretliyse localStorage (tarayıcı kapansa da kalıcı),
// işaretli değilse sessionStorage (sekme/tarayıcı kapanınca silinir) —
// aksi halde her iki durumda da localStorage kullanılırsa "hatırlama"
// seçeneğinin kısa vadede hiçbir görünür etkisi olmaz (24 saat dolana kadar
// fark edilmez), kafa karıştırıcı olur.

const ACCESS_TOKEN_KEY = 'access_token'
const REFRESH_TOKEN_KEY = 'refresh_token'

export function getAccessToken(): string | null {
  return localStorage.getItem(ACCESS_TOKEN_KEY) ?? sessionStorage.getItem(ACCESS_TOKEN_KEY)
}

export function getRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY) ?? sessionStorage.getItem(REFRESH_TOKEN_KEY)
}

/**
 * rememberMe belirtilmezse (örn. token yenileme sırasında), tokenların
 * zaten hangi storage'da tutulduğu korunur — orijinal login tercihi değişmez.
 */
export function setTokens(access: string, refresh: string, rememberMe?: boolean): void {
  const useLocal = rememberMe ?? localStorage.getItem(ACCESS_TOKEN_KEY) !== null
  const store = useLocal ? localStorage : sessionStorage
  const other = useLocal ? sessionStorage : localStorage
  other.removeItem(ACCESS_TOKEN_KEY)
  other.removeItem(REFRESH_TOKEN_KEY)
  store.setItem(ACCESS_TOKEN_KEY, access)
  store.setItem(REFRESH_TOKEN_KEY, refresh)
}

export function clearTokens(): void {
  localStorage.removeItem(ACCESS_TOKEN_KEY)
  localStorage.removeItem(REFRESH_TOKEN_KEY)
  sessionStorage.removeItem(ACCESS_TOKEN_KEY)
  sessionStorage.removeItem(REFRESH_TOKEN_KEY)
}
