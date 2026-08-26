import { createI18n } from 'vue-i18n'
import en from './locales/en.json'
import tr from './locales/tr.json'

export type AppLocale = 'tr' | 'en'

const STORAGE_KEY = 'locale'

function getSavedLocale(): AppLocale {
  return localStorage.getItem(STORAGE_KEY) === 'en' ? 'en' : 'tr'
}

export const i18n = createI18n({
  legacy: false,
  locale: getSavedLocale(),
  fallbackLocale: 'tr',
  messages: { tr, en },
})

/** i18n metinlerini değiştirir, İntl formatlarının (para/tarih) da bunu okuyabilmesi

 * için tek gerçek kaynak burası — lib/utils/format.ts da bu locale'i kullanır. */
export function setLocale(locale: AppLocale): void {
  i18n.global.locale.value = locale
  localStorage.setItem(STORAGE_KEY, locale)
}

export function getLocale(): AppLocale {
  return i18n.global.locale.value
}
