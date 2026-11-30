<script setup>
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { apiFetch } from '../api'
import { validateAuthForm } from '../validation'

const props = defineProps({
  role: { type: String, required: true },
  mode: { type: String, required: true },
})

const router = useRouter()
const form = ref({
  name: '',
  username: '',
  email: '',
  phone: '',
  password: '',
})
const submitting = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const isSignup = computed(() => props.mode === 'signup')
const title = computed(() => {
  if (isSignup.value) return 'Create your account'
  if (props.role === 'admin') return 'Admin log in'
  if (props.role === 'staff') return 'Staff log in'
  return 'Welcome back'
})

async function submitForm() {
  errorMessage.value = ''
  successMessage.value = ''
  const validationError = validateAuthForm(form.value, isSignup.value)
  if (validationError) {
    errorMessage.value = validationError
    return
  }
  submitting.value = true

  const endpoint = isSignup.value
    ? '/api/user/register'
    : `/api/${props.role}/login`
  const payload = isSignup.value
    ? {
        name: form.value.name,
        username: form.value.username,
        email: form.value.email,
        phone: form.value.phone,
        password: form.value.password,
      }
    : { email: form.value.email, password: form.value.password }

  try {
    const response = await apiFetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Something went wrong. Please try again.')
    }

    if (isSignup.value) {
      await router.replace({ name: 'login', query: { registered: '1' } })
      return
    }

    sessionStorage.setItem('access_token', result.access_token)
    sessionStorage.setItem('refresh_token', result.refresh_token)
    sessionStorage.setItem('user_role', props.role)
    if (props.role === 'admin') {
      await router.replace({ name: 'admin-dashboard' })
      return
    }
    if (props.role === 'staff') {
      await router.replace({ name: 'staff-dashboard' })
      return
    }
    await router.replace({ name: 'user-dashboard' })
  } catch (error) {
    errorMessage.value =
      error instanceof TypeError
        ? 'Unable to reach the server. Please try again.'
        : error.message
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <RouterLink class="brand" to="/" aria-label="Trailhead home">
      <span class="brand-mark">T</span><span>Trailhead</span>
    </RouterLink>

    <div class="auth-layout">
      <aside class="auth-story">
        <p class="eyebrow">GO BEYOND THE EVERYDAY</p>
        <h2>There’s a whole world<br />waiting <span>out there.</span></h2>
        <p>Find a trail that moves you. We’ll help you take the first step—and every one after.</p>
        <div class="auth-story-mark" aria-hidden="true">
          <span class="auth-mountain auth-mountain-back"></span>
          <span class="auth-mountain auth-mountain-front"></span>
          <span class="auth-story-path"></span>
        </div>
        <div class="auth-story-footer"><span>01</span><i></i><span>MADE FOR THE WAY OUT</span></div>
      </aside>

      <section class="auth-card">
        <RouterLink class="back-link" to="/">← Back to home</RouterLink>
        <h1>{{ title }}</h1>
        <p class="form-intro">
          {{ isSignup ? 'Create an account and start planning your next adventure.' : 'Enter your details to continue to your workspace.' }}
        </p>

        <p v-if="$route.query.registered && !isSignup" class="notice" role="status">
          Account created. Please log in.
        </p>

        <form @submit.prevent="submitForm">
          <template v-if="isSignup">
            <label for="name">Name</label>
            <input id="name" v-model="form.name" autocomplete="name" maxlength="100" required />

            <label for="username">Username</label>
            <input id="username" v-model="form.username" autocomplete="username" maxlength="50" required />
          </template>

          <label for="email">Email</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            autocomplete="email"
            maxlength="120"
            required
          />

          <template v-if="isSignup">
            <label for="phone">Phone</label>
            <input id="phone" v-model="form.phone" type="tel" inputmode="numeric" autocomplete="tel" maxlength="10" required />
          </template>

          <label for="password">Password</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            :autocomplete="isSignup ? 'new-password' : 'current-password'"
            :minlength="isSignup ? 8 : undefined"
            maxlength="128"
            required
          />

          <p v-if="errorMessage" class="error" role="alert">{{ errorMessage }}</p>
          <p v-if="successMessage" class="notice" role="status">{{ successMessage }}</p>

          <button class="button submit-button" type="submit" :disabled="submitting">
            {{ submitting ? 'Please wait…' : isSignup ? 'Create account' : 'Log in' }}
            <span aria-hidden="true">→</span>
          </button>
        </form>

        <p v-if="role === 'user'" class="switch-link">
          <template v-if="isSignup">
            Already registered? <RouterLink to="/login">Log in</RouterLink>
          </template>
          <template v-else>
            New here? <RouterLink to="/signup">Create an account</RouterLink>
          </template>
        </p>
      </section>
    </div>
  </main>
</template>
