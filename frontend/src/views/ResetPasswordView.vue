<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/lib/api/client'
import * as authApi from '@/lib/api/auth'
import { resetPasswordSchema } from '@/lib/schemas/auth'

const route = useRoute()
const router = useRouter()
const token = (route.query.token as string) ?? ''

const serverError = ref<string | null>(null)
const isSubmitting = ref(false)
const success = ref(false)

const { defineField, handleSubmit, errors } = useForm({
  validationSchema: toTypedSchema(resetPasswordSchema),
})

const [password, passwordAttrs] = defineField('password')
const [confirmPassword, confirmPasswordAttrs] = defineField('confirmPassword')

const onSubmit = handleSubmit(async (values) => {
  serverError.value = null
  isSubmitting.value = true
  try {
    await authApi.resetPassword(token, values.password)
    success.value = true
    setTimeout(() => router.push('/login'), 2000)
  } catch (e) {
    serverError.value = e instanceof ApiError ? e.message : 'Şifre sıfırlanamadı'
  } finally {
    isSubmitting.value = false
  }
})
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-bg-primary px-4">
    <div class="w-full max-w-sm rounded-lg border border-border bg-bg-card p-6 shadow-[var(--shadow)]">
      <h1 class="mb-6 text-xl font-semibold text-text-primary">Yeni Şifre Belirle</h1>

      <p v-if="!token" class="text-sm text-expense">
        Geçersiz bağlantı. Şifre sıfırlama bağlantısını email'inden tekrar kullan.
      </p>

      <template v-else-if="success">
        <p class="text-sm text-income">Şifren güncellendi. Giriş sayfasına yönlendiriliyorsun...</p>
      </template>

      <form v-else @submit="onSubmit">
        <div class="mb-4">
          <label class="mb-1 block text-sm text-text-secondary" for="password">Yeni Şifre</label>
          <input
            id="password"
            v-model="password"
            v-bind="passwordAttrs"
            type="password"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
          <p v-if="errors.password" class="mt-1 text-sm text-expense">{{ errors.password }}</p>
        </div>
        <div class="mb-4">
          <label class="mb-1 block text-sm text-text-secondary" for="confirmPassword">Yeni Şifre (tekrar)</label>
          <input
            id="confirmPassword"
            v-model="confirmPassword"
            v-bind="confirmPasswordAttrs"
            type="password"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
          <p v-if="errors.confirmPassword" class="mt-1 text-sm text-expense">{{ errors.confirmPassword }}</p>
        </div>

        <p v-if="serverError" class="mb-4 text-sm text-expense">{{ serverError }}</p>

        <button
          type="submit"
          :disabled="isSubmitting"
          class="w-full rounded-md bg-accent px-4 py-2 font-medium text-white hover:bg-accent-hover disabled:opacity-50"
        >
          {{ isSubmitting ? 'Kaydediliyor...' : 'Şifreyi Güncelle' }}
        </button>
      </form>

      <RouterLink to="/login" class="mt-4 block text-center text-sm text-accent hover:text-accent-hover">
        Giriş sayfasına dön
      </RouterLink>
    </div>
  </div>
</template>
