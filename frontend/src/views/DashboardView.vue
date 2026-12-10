
<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest } from '../api'

const router = useRouter()

const user = ref(null)
const loading = ref(true)
const error = ref('')

const dashboardItems = [
  {
    title: 'Browse Jobs',
    description: 'Explore available freelance opportunities.',
    icon: '💼',
    path: '/jobs'
  },
  {
    title: 'My Proposals',
    description: 'Track proposals you submitted to clients.',
    icon: '📨',
    path: '/my-proposals'
  },
  {
    title: 'Received Proposals',
    description: 'Review and respond to proposals from freelancers.',
    icon: '📩',
    path: '/received-proposals'
  },
  {
    title: 'My Contracts',
    description: 'View and manage your active contracts.',
    icon: '📄',
    path: '/contracts'
  },
  {
    title: 'My Payments',
    description: 'Record and track payments for your contracts.',
    icon: '💳',
    path: '/payments'
  },
  {
    title: 'My Profile',
    description: 'Manage your freelancer profile and skills.',
    icon: '👤',
    path: '/profile'
  },
  {
  title: 'My Reviews',
  description: 'Give feedback and view reviews from clients and freelancers.',
  icon: '⭐',
  path: '/reviews'
  },
]

async function loadUser() {
  loading.value = true
  error.value = ''

  try {
    user.value = await apiRequest('/auth/me')
  } catch (err) {
    error.value = 'Your session has expired. Please sign in again.'
    user.value = null
    router.push('/login')
  } finally {
    loading.value = false
  }
}

async function logout() {
  try {
    await apiRequest('/auth/logout', {
      method: 'POST'
    })
  } catch (err) {
    console.error('Logout error:', err)
  } finally {
    user.value = null
    router.push('/login')
  }
}

onMounted(loadUser)
</script>

<template>
  <div class="dashboard-page">
    <nav class="dashboard-navbar">
      <router-link to="/" class="dashboard-brand">
        FreelanceHub
      </router-link>

      <div class="dashboard-nav-right">
        <span v-if="user" class="user-name">
          {{ user.full_name }}
        </span>

        <button class="logout-btn" @click="logout">
          Logout
        </button>
      </div>
    </nav>

    <main class="dashboard-container">
      <div v-if="loading" class="dashboard-message">
        Loading your dashboard...
      </div>

      <div v-else-if="error" class="dashboard-message form-error">
        {{ error }}
      </div>

      <template v-else-if="user">
        <section class="dashboard-welcome">
          <div>
            <p class="dashboard-tagline">YOUR FREELANCE JOURNEY STARTS HERE</p>
            <h1>Welcome, {{ user.full_name }}!</h1>
            <p>Manage your work and discover new opportunities.</p>
          </div>

          <div class="account-badge">
            <span>Account Status</span>
            <strong>{{ user.account_status }}</strong>
          </div>
        </section>

        <section class="dashboard-stats">
          <div class="stat-card">
            <span>Account ID</span>
            <strong>#{{ user.user_id }}</strong>
          </div>

          <div class="stat-card">
            <span>Account Role</span>
            <strong>{{ user.role }}</strong>
          </div>

          <div class="stat-card">
            <span>Location</span>
            <strong>{{ user.city }}, {{ user.country }}</strong>
          </div>
        </section>

        <section class="dashboard-section">
          <h2>Quick Access</h2>
          <p class="section-description">
            Choose a section to continue.
          </p>

          <div class="dashboard-grid">
            <article
              v-for="item in dashboardItems"
              :key="item.title"
              class="dashboard-card"
            >
              <div class="dashboard-icon">{{ item.icon }}</div>
              <h3>{{ item.title }}</h3>
              <p>{{ item.description }}</p>

              <button
                class="dashboard-card-btn"
                @click="router.push(item.path)"
              >
                Open Section →
              </button>
            </article>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>
