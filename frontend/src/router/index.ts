import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/useAuthStore'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: () => import('@/components/layout/AppLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'dashboard',
          component: () => import('@/views/DashboardView.vue'),
        },
        {
          path: 'gelirler',
          name: 'income',
          component: () => import('@/views/GelirlerView.vue'),
        },
        {
          path: 'giderler',
          name: 'expenses',
          component: () => import('@/views/GiderlerView.vue'),
        },
        {
          path: 'hesaplar',
          name: 'accounts',
          component: () => import('@/views/AccountsView.vue'),
        },
        {
          path: 'kartlar',
          name: 'cards',
          component: () => import('@/views/KartlarView.vue'),
        },
        {
          path: 'kartlar/:id',
          name: 'card-detail',
          component: () => import('@/views/KartDetayView.vue'),
        },
        {
          path: 'islemler',
          name: 'transactions',
          component: () => import('@/views/TransactionsView.vue'),
        },
        {
          path: 'csv-ice-aktar',
          name: 'csv-import',
          component: () => import('@/views/CsvImportView.vue'),
        },
        {
          path: 'takvim',
          name: 'calendar',
          component: () => import('@/views/TakvimView.vue'),
        },
        {
          path: 'hedefler',
          name: 'goals',
          component: () => import('@/views/HedeflerView.vue'),
        },
        {
          path: 'butce',
          name: 'budget',
          component: () => import('@/views/ButceView.vue'),
        },
        {
          path: 'abonelikler',
          name: 'subscriptions',
          component: () => import('@/views/AbonelikView.vue'),
        },
        {
          path: 'simulasyon',
          name: 'simulator',
          component: () => import('@/views/SimulatorView.vue'),
        },
        {
          path: 'yatirimlar',
          name: 'investments',
          component: () => import('@/views/YatirimlarView.vue'),
        },
        {
          path: 'raporlar',
          name: 'reports',
          component: () => import('@/views/RaporlarView.vue'),
        },
        {
          path: 'bildirimler',
          name: 'notifications',
          component: () => import('@/views/BildirimlerView.vue'),
        },
        {
          path: 'profil',
          name: 'profile',
          component: () => import('@/views/ProfilView.vue'),
        },
        {
          path: 'ayarlar',
          name: 'settings',
          component: () => import('@/views/AyarlarView.vue'),
        },
      ],
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
    },
    {
      path: '/sifremi-unuttum',
      name: 'forgot-password',
      component: () => import('@/views/ForgotPasswordView.vue'),
    },
    {
      path: '/sifre-sifirla',
      name: 'reset-password',
      component: () => import('@/views/ResetPasswordView.vue'),
    },
  ],
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: 'login' }
  }

  if (to.name === 'login' && authStore.isAuthenticated) {
    return { path: '/' }
  }
})

export default router
