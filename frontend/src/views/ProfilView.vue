<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { ApiError } from '@/lib/api/client'
import { useAuthStore } from '@/stores/useAuthStore'

const { t } = useI18n()
const authStore = useAuthStore()

const CURRENCIES = ['TRY', 'USD', 'EUR']

const profileForm = reactive({
  name: authStore.user?.name ?? '',
  currency: authStore.user?.currency ?? 'TRY',
})
const profileSaving = ref(false)
const profileMessage = ref<string | null>(null)
const profileError = ref<string | null>(null)

async function saveProfile(): Promise<void> {
  profileSaving.value = true
  profileMessage.value = null
  profileError.value = null
  try {
    await authStore.updateProfile({ name: profileForm.name || null, currency: profileForm.currency })
    profileMessage.value = t('profile.saved')
  } catch (e) {
    profileError.value = e instanceof ApiError ? e.message : t('profile.notSaved')
  } finally {
    profileSaving.value = false
  }
}

const passwordForm = reactive({ current_password: '', new_password: '', confirm: '' })
const passwordSaving = ref(false)
const passwordMessage = ref<string | null>(null)
const passwordError = ref<string | null>(null)

async function savePassword(): Promise<void> {
  passwordError.value = null
  passwordMessage.value = null
  if (passwordForm.new_password !== passwordForm.confirm) {
    passwordError.value = t('profile.passwordMismatch')
    return
  }
  passwordSaving.value = true
  try {
    await authStore.changePassword({
      current_password: passwordForm.current_password,
      new_password: passwordForm.new_password,
    })
    passwordMessage.value = t('profile.passwordChanged')
    passwordForm.current_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm = ''
  } catch (e) {
    passwordError.value = e instanceof ApiError ? e.message : t('profile.passwordChangeError')
  } finally {
    passwordSaving.value = false
  }
}
</script>

<template>
  <div class="p-6">
    <h1 class="mb-6 text-xl font-semibold text-text-primary">{{ t('profile.title') }}</h1>

    <div class="max-w-lg space-y-6">
      <!-- Profil bilgileri -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-4 text-sm font-medium text-text-secondary">{{ t('profile.infoTitle') }}</h2>
        <form class="space-y-4" @submit.prevent="saveProfile">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('profile.email') }}</label>
            <input
              :value="authStore.user?.email"
              disabled
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-muted outline-none"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('profile.name') }}</label>
            <input
              v-model="profileForm.name"
              :placeholder="t('profile.namePlaceholder')"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('profile.currency') }}</label>
            <select
              v-model="profileForm.currency"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            >
              <option v-for="c in CURRENCIES" :key="c" :value="c">{{ c }}</option>
            </select>
          </div>
          <p v-if="profileMessage" class="text-sm text-income">{{ profileMessage }}</p>
          <p v-if="profileError" class="text-sm text-expense">{{ profileError }}</p>
          <button
            type="submit"
            :disabled="profileSaving"
            class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover disabled:opacity-50"
          >
            {{ t('common.save') }}
          </button>
        </form>
      </div>

      <!-- Şifre değiştir -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-4 text-sm font-medium text-text-secondary">{{ t('profile.passwordTitle') }}</h2>
        <form class="space-y-4" @submit.prevent="savePassword">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('profile.currentPassword') }}</label>
            <input
              v-model="passwordForm.current_password"
              type="password"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('profile.newPassword') }}</label>
            <input
              v-model="passwordForm.new_password"
              type="password"
              required
              minlength="8"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('profile.newPasswordAgain') }}</label>
            <input
              v-model="passwordForm.confirm"
              type="password"
              required
              minlength="8"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <p v-if="passwordMessage" class="text-sm text-income">{{ passwordMessage }}</p>
          <p v-if="passwordError" class="text-sm text-expense">{{ passwordError }}</p>
          <button
            type="submit"
            :disabled="passwordSaving"
            class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover disabled:opacity-50"
          >
            {{ t('profile.changePassword') }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>
