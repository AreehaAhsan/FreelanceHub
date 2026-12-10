
<script setup>
import { ref } from 'vue'
import { apiRequest } from '../api'
import { useRouter } from 'vue-router'

const router = useRouter()

const email = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')

async function login() {
  error.value = ''
  success.value = ''
  loading.value = true

  try {
    const result = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        email: email.value,
        password: password.value
      })
    })

    success.value = `Welcome, ${result.user.full_name}! Login successful.`

    // Verify that the authentication cookie works.
    const user = await apiRequest('/auth/me')

    console.log('Authenticated user:', user)

    // Temporary redirect until we build the dashboard.
    await router.push('/dashboard')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-card">
      <router-link to="/" class="brand">FreelanceHub</router-link>

      <h1>Welcome Back</h1>
      <p>Sign in to continue to your account.</p>

      <form @submit.prevent="login">
        <label>Email Address</label>
        <input
          v-model="email"
          type="email"
          placeholder="Enter your email"
          required
        />

        <label>Password</label>
        <input
          v-model="password"
          type="password"
          placeholder="Enter your password"
          required
        />

        <p v-if="error" class="form-error">{{ error }}</p>
        <p v-if="success" class="form-success">{{ success }}</p>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Signing In...' : 'Sign In' }}
        </button>
      </form>

      <p class="bottom-text">
        Don't have an account?
        <router-link to="/register">Create Account</router-link>
      </p>
    </div>
  </div>
</template>
