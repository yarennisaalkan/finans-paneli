<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { loginSchema } from '@/lib/schemas/auth'
import { ApiError } from '@/lib/api/client'
import { useAuthStore } from '@/stores/useAuthStore'

const router = useRouter()
const authStore = useAuthStore()
const serverError = ref<string | null>(null)
const isSubmitting = ref(false)

const { defineField, handleSubmit, errors } = useForm({
  validationSchema: toTypedSchema(loginSchema),
  initialValues: { rememberMe: false },
})

const [email, emailAttrs] = defineField('email')
const [password, passwordAttrs] = defineField('password')
const [rememberMe, rememberMeAttrs] = defineField('rememberMe')

const onSubmit = handleSubmit(async (values) => {
  serverError.value = null
  isSubmitting.value = true
  try {
    await authStore.login(values.email, values.password, values.rememberMe ?? false)
    router.push('/')
  } catch (e) {
    serverError.value = e instanceof ApiError ? e.message : 'Giriş yapılamadı'
  } finally {
    isSubmitting.value = false
  }
})
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-bg-primary px-4">
    <form
      class="w-full max-w-sm rounded-lg bg-bg-card p-6 shadow-[var(--shadow)] border border-border"
      @submit="onSubmit"
    >
      <h1 class="mb-6 text-xl font-semibold text-text-primary">Giriş Yap</h1>

      <div class="mb-4">
        <label class="mb-1 block text-sm text-text-secondary" for="email">Email</label>
        <input
          id="email"
          v-model="email"
          v-bind="emailAttrs"
          type="email"
          class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
        />
        <p v-if="errors.email" class="mt-1 text-sm text-expense">{{ errors.email }}</p>
      </div>

      <div class="mb-4">
        <label class="mb-1 block text-sm text-text-secondary" for="password">Şifre</label>
        <input
          id="password"
          v-model="password"
          v-bind="passwordAttrs"
          type="password"
          class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
        />
        <p v-if="errors.password" class="mt-1 text-sm text-expense">{{ errors.password }}</p>
      </div>

      <div class="mb-4 flex items-center gap-2">
        <input
          id="rememberMe"
          v-model="rememberMe"
          v-bind="rememberMeAttrs"
          type="checkbox"
          class="h-4 w-4"
        />
        <label class="text-sm text-text-secondary" for="rememberMe">Beni hatırla</label>
      </div>

      <RouterLink to="/sifremi-unuttum" class="mb-4 block text-sm text-accent hover:text-accent-hover">
        Şifremi unuttum
      </RouterLink>

      <p v-if="serverError" class="mb-4 text-sm text-expense">{{ serverError }}</p>

      <button
        type="submit"
        :disabled="isSubmitting"
        class="w-full rounded-md bg-accent px-4 py-2 font-medium text-white hover:bg-accent-hover disabled:opacity-50"
      >
        {{ isSubmitting ? 'Giriş yapılıyor...' : 'Giriş Yap' }}
      </button>
    </form>
  </div>
</template>
