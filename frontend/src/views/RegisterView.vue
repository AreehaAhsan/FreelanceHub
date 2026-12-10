
<script setup>
import { ref } from 'vue'
import { apiRequest } from '../api'

const full_name = ref('')
const email = ref('')
const password = ref('')
const phone_number = ref('')
const country = ref('')
const city = ref('')

const loading = ref(false)
const error = ref('')
const success = ref('')

async function register() {
  error.value = ''
  success.value = ''
  loading.value = true

  try {
    const result = await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        full_name: full_name.value,
        email: email.value,
        password: password.value,
        phone_number: phone_number.value || null,
        country: country.value,
        city: city.value
      })
    })

    success.value = 'Account created successfully! You can now sign in.'
    
    full_name.value = ''
    email.value = ''
    password.value = ''
    phone_number.value = ''
    country.value = ''
    city.value = ''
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

      <h1>Create Account</h1>
      <p>Join FreelanceHub and start growing.</p>

      <form @submit.prevent="register">
        <label>Full Name</label>
        <input
          v-model="full_name"
          type="text"
          placeholder="Enter your full name"
          minlength="2"
          maxlength="100"
          required
        />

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
          placeholder="Minimum 8 characters"
          minlength="8"
          maxlength="72"
          required
        />

        <label>Phone Number (Optional)</label>
        <input
          v-model="phone_number"
          type="tel"
          placeholder="Enter your phone number"
        />

        <label>Country</label>
        <input
          v-model="country"
          type="text"
          placeholder="Enter your country"
          minlength="2"
          maxlength="50"
          required
        />

        <label>City</label>
        <input
          v-model="city"
          type="text"
          placeholder="Enter your city"
          minlength="2"
          maxlength="50"
          required
        />

        <p v-if="error" class="form-error">{{ error }}</p>
        <p v-if="success" class="form-success">{{ success }}</p>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Creating Account...' : 'Create Account' }}
        </button>
      </form>

      <p class="bottom-text">
        Already registered?
        <router-link to="/login">Sign In</router-link>
      </p>
    </div>
  </div>
</template>
