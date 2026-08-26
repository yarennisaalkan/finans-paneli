import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './style.css'
import App from './App.vue'
import { i18n } from './i18n'
import router from './router'
import { initTheme } from './lib/utils/theme'
import { useAuthStore } from './stores/useAuthStore'

async function bootstrap(): Promise<void> {
  initTheme()

  const app = createApp(App)
  app.use(createPinia())
  app.use(i18n)

  const authStore = useAuthStore()
  await authStore.restoreSession()

  app.use(router)
  app.mount('#app')
}

bootstrap()
