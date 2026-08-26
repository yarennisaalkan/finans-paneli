<script setup lang="ts">
import { markRaw, type Component } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  BarChart3,
  Bell,
  Calculator,
  CreditCard,
  Upload,
  LayoutDashboard,
  LineChart,
  ListOrdered,
  PiggyBank,
  Repeat,
  Settings,
  Target,
  TrendingDown,
  TrendingUp,
  User,
  Wallet,
} from 'lucide-vue-next'
import { computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useUiStore } from '@/stores/useUiStore'
import { useAuthStore } from '@/stores/useAuthStore'
import { useNotificationsStore } from '@/stores/useNotificationsStore'

const { t } = useI18n()
const ui = useUiStore()
const authStore = useAuthStore()
const notificationsStore = useNotificationsStore()
const router = useRouter()
const route = useRoute()

onMounted(notificationsStore.fetch)

interface NavItem {
  label: string
  to: string
  icon: Component
  ready: boolean
  badge?: () => number
}
interface NavGroup {
  title: string | null
  items: NavItem[]
}

// ready=false → henüz yapılmadı (ileriki günler), tıklanamaz "yakında" olarak görünür
const groups = computed<NavGroup[]>(() => [
  {
    title: null,
    items: [
      { label: t('sidebar.dashboard'), to: '/', icon: markRaw(LayoutDashboard), ready: true },
    ],
  },
  {
    title: t('sidebar.groupMoney'),
    items: [
      { label: t('sidebar.incomes'), to: '/gelirler', icon: markRaw(TrendingUp), ready: true },
      { label: t('sidebar.expenses'), to: '/giderler', icon: markRaw(TrendingDown), ready: true },
      { label: t('sidebar.accounts'), to: '/hesaplar', icon: markRaw(Wallet), ready: true },
      { label: t('sidebar.transactions'), to: '/islemler', icon: markRaw(ListOrdered), ready: true },
      { label: t('sidebar.cards'), to: '/kartlar', icon: markRaw(CreditCard), ready: true },
      { label: t('sidebar.csvImport'), to: '/csv-ice-aktar', icon: markRaw(Upload), ready: true },
    ],
  },
  {
    title: t('sidebar.groupPlanning'),
    items: [
      { label: t('sidebar.goals'), to: '/hedefler', icon: markRaw(Target), ready: true },
      { label: t('sidebar.budget'), to: '/butce', icon: markRaw(PiggyBank), ready: true },
      { label: t('sidebar.subscriptions'), to: '/abonelikler', icon: markRaw(Repeat), ready: true },
      { label: t('sidebar.simulator'), to: '/simulasyon', icon: markRaw(Calculator), ready: true },
    ],
  },
  {
    title: t('sidebar.groupAnalysis'),
    items: [
      { label: t('sidebar.investments'), to: '/yatirimlar', icon: markRaw(LineChart), ready: true },
      { label: t('sidebar.reports'), to: '/raporlar', icon: markRaw(BarChart3), ready: true },
    ],
  },
  {
    title: t('sidebar.groupSystem'),
    items: [
      {
        label: t('sidebar.notifications'), to: '/bildirimler', icon: markRaw(Bell), ready: true,
        badge: () => notificationsStore.unreadCount,
      },
      { label: t('sidebar.profile'), to: '/profil', icon: markRaw(User), ready: true },
      { label: t('sidebar.settings'), to: '/ayarlar', icon: markRaw(Settings), ready: true },
    ],
  },
])

function isActive(to: string): boolean {
  if (to === '/') return route.path === '/'
  return route.path === to || route.path.startsWith(`${to}/`)
}

const userInitial = () => (authStore.user?.email?.[0] ?? '?').toUpperCase()

async function handleLogout(): Promise<void> {
  await authStore.logout()
  router.push('/login')
}
</script>

<template>
  <aside
    class="sticky top-0 flex h-screen shrink-0 flex-col overflow-hidden bg-bg-sidebar transition-all duration-200"
    :class="ui.sidebarCollapsed ? 'w-16' : 'w-56'"
  >
    <!-- Logo + collapse -->
    <div class="flex items-center justify-between px-4 py-4">
      <span v-if="!ui.sidebarCollapsed" class="font-semibold text-white">{{ t('sidebar.appName') }}</span>
      <button class="text-text-sidebar transition-colors hover:text-white" @click="ui.toggleSidebar()">
        ☰
      </button>
    </div>

    <!-- Navigasyon grupları -->
    <nav class="flex-1 overflow-y-auto px-2 pb-2">
      <div v-for="(group, gi) in groups" :key="gi">
        <!-- Grup ayracı -->
        <div
          v-if="gi > 0"
          class="my-2 border-t border-white/20"
        />
        <p
          v-if="group.title && !ui.sidebarCollapsed"
          class="px-3 pb-1 pt-2 text-[10px] font-semibold uppercase tracking-wider text-text-sidebar-faint"
        >
          {{ group.title }}
        </p>

        <template v-for="item in group.items" :key="item.to">
          <!-- Hazır: tıklanabilir link -->
          <RouterLink
            v-if="item.ready"
            :to="item.to"
            class="relative flex items-center gap-3 rounded-md px-3 py-2 text-sm text-text-sidebar transition-colors hover:bg-white/10 hover:text-white"
            :class="{ 'bg-accent !text-white': isActive(item.to), 'justify-center': ui.sidebarCollapsed }"
            :title="ui.sidebarCollapsed ? item.label : undefined"
          >
            <component :is="item.icon" class="h-4 w-4 shrink-0" />
            <span v-if="!ui.sidebarCollapsed" class="flex-1">{{ item.label }}</span>
            <span
              v-if="item.badge && item.badge() > 0"
              class="rounded-full bg-expense px-1.5 py-0.5 text-[10px] font-semibold text-white"
              :class="{ 'absolute right-1 top-1': ui.sidebarCollapsed }"
            >
              {{ item.badge() }}
            </span>
          </RouterLink>

          <!-- Yakında: pasif -->
          <div
            v-else
            class="flex items-center gap-3 rounded-md px-3 py-2 text-sm text-text-sidebar-faint"
            :class="{ 'justify-center': ui.sidebarCollapsed }"
            :title="ui.sidebarCollapsed ? `${item.label} (${t('sidebar.comingSoon')})` : undefined"
          >
            <component :is="item.icon" class="h-4 w-4 shrink-0" />
            <span v-if="!ui.sidebarCollapsed" class="flex-1">{{ item.label }}</span>
            <span
              v-if="!ui.sidebarCollapsed"
              class="rounded bg-white/5 px-1.5 py-0.5 text-[9px] uppercase text-text-sidebar-faint"
            >{{ t('sidebar.comingSoon') }}</span>
          </div>
        </template>
      </div>
    </nav>

    <!-- Kullanıcı + çıkış -->
    <div class="border-t border-white/20 p-2">
      <div
        class="flex items-center gap-2 rounded-md px-2 py-2"
        :class="{ 'justify-center': ui.sidebarCollapsed }"
      >
        <div class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-accent text-sm font-medium text-white">
          {{ userInitial() }}
        </div>
        <div v-if="!ui.sidebarCollapsed" class="min-w-0 flex-1">
          <p class="truncate text-xs text-text-sidebar">{{ authStore.user?.email }}</p>
        </div>
        <button
          v-if="!ui.sidebarCollapsed"
          class="text-text-sidebar transition-colors hover:text-white"
          :title="t('sidebar.logout')"
          @click="handleLogout"
        >
          ⎋
        </button>
      </div>
      <button
        v-if="ui.sidebarCollapsed"
        class="mt-1 w-full rounded-md px-3 py-2 text-center text-sm text-text-sidebar transition-colors hover:bg-white/10 hover:text-white"
        :title="t('sidebar.logout')"
        @click="handleLogout"
      >
        ⎋
      </button>
    </div>
  </aside>
</template>
