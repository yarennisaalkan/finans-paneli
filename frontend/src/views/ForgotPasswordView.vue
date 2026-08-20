<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod'
import { useForm } from 'vee-validate'
import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import * as authApi from '@/lib/api/auth'
import { forgotPasswordSchema } from '@/lib/schemas/auth'

const submitted = ref(false)
const isSubmitting = ref(false)

const { defineField, handleSubmit, errors } = useForm({
  validationSchema: toTypedSchema(forgotPasswordSchema),
})

const [email, emailAttrs] = defineField('email')

const onSubmit = handleSubmit(async (values) => {
  isSubmitting.value = true
  try {
    await authApi.forgotPassword(values.email)
  } finally {
    // Email kayıtlı olsun olmasın aynı sonucu gösteriyoruz (backend de aynısını yapıyor) —
    // bir email adresinin sistemde olup olmadığını dışarıya sızdırmamak için.
    isSubmitting.value = false
    submitted.value = true
  }
})
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-bg-primary px-4">
    <div class="w-full max-w-sm rounded-lg border border-border bg-bg-card p-6 shadow-[var(--shadow)]">
      <h1 class="mb-2 text-xl font-semibold text-text-primary">Şifremi Unuttum</h1>

      <template v-if="!submitted">
        <p class="mb-6 text-sm text-text-secondary">
          Email adresini gir, şifre sıfırlama bağlantısı gönderelim.
        </p>
        <form @submit="onSubmit">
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
          <button
            type="submit"
            :disabled="isSubmitting"
            class="w-full rounded-md bg-accent px-4 py-2 font-medium text-white hover:bg-accent-hover disabled:opacity-50"
          >
            {{ isSubmitting ? 'Gönderiliyor...' : 'Sıfırlama Bağlantısı Gönder' }}
          </button>
        </form>
      </template>

      <template v-else>
        <p class="mb-6 text-sm text-text-secondary">
          Eğer bu email adresi sistemde kayıtlıysa, şifre sıfırlama bağlantısı gönderildi.
          Gelen kutunu (ve spam klasörünü) kontrol et.
        </p>
      </template>

      <RouterLink to="/login" class="mt-4 block text-center text-sm text-accent hover:text-accent-hover">
        Giriş sayfasına dön
      </RouterLink>
    </div>
  </div>
</template>
