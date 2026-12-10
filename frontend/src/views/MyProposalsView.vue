
<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest } from '../api'

const router = useRouter()

const proposals = ref([])
const loading = ref(true)
const error = ref('')

async function loadProposals() {
  loading.value = true
  error.value = ''

  try {
    const result = await apiRequest('/proposals/my')
    proposals.value = Array.isArray(result) ? result : []
  } catch (err) {
    error.value = err.message || 'Could not load your proposals.'
  } finally {
    loading.value = false
  }
}

function statusClass(status) {
  if (status === 'Accepted') return 'accepted'
  if (status === 'Rejected') return 'rejected'
  return 'pending'
}

function formatAmount(amount) {
  return Number(amount).toLocaleString('en-PK')
}

onMounted(loadProposals)
</script>

<template>
  <div class="page">
    <nav class="navbar">
      <router-link to="/dashboard" class="brand">
        FreelanceHub
      </router-link>

      <div class="nav-links">
        <router-link to="/dashboard">Dashboard</router-link>
        <router-link to="/jobs">Browse Jobs</router-link>
        <router-link to="/my-proposals">My Proposals</router-link>
      </div>
    </nav>

    <main class="container">
      <section class="heading">
        <p class="eyebrow">TRACK YOUR APPLICATIONS</p>
        <h1>My Proposals</h1>
        <p>Review the proposals you have submitted to clients.</p>
      </section>

      <div class="toolbar">
        <h2>Your Submissions</h2>
        <button @click="loadProposals" :disabled="loading">
          {{ loading ? 'Loading...' : 'Refresh' }}
        </button>
      </div>

      <div v-if="loading" class="message">
        Loading your proposals...
      </div>

      <div v-else-if="error" class="alert error">
        {{ error }}
        <button @click="loadProposals">Try Again</button>
      </div>

      <div v-else-if="proposals.length === 0" class="empty">
        <div class="empty-icon">📨</div>
        <h2>No proposals yet</h2>
        <p>
          You haven't submitted any proposals.
          Browse jobs to find your next opportunity.
        </p>
        <button @click="router.push('/jobs')">
          Browse Jobs
        </button>
      </div>

      <section v-else class="proposal-list">
        <article
          v-for="proposal in proposals"
          :key="proposal.proposal_id"
          class="proposal-card"
        >
          <div class="card-header">
            <div>
              <p class="proposal-id">
                PROPOSAL #{{ proposal.proposal_id }}
              </p>
              <h3>Job #{{ proposal.job_id }}</h3>
            </div>

            <span
              class="status"
              :class="statusClass(proposal.proposal_status)"
            >
              {{ proposal.proposal_status }}
            </span>
          </div>

          <p class="cover-letter">
            {{ proposal.cover_letter }}
          </p>

          <div class="details">
            <div>
              <span>Proposed Amount</span>
              <strong>{{ formatAmount(proposal.proposed_amount) }}</strong>
            </div>

            <div>
              <span>Estimated Duration</span>
              <strong>{{ proposal.proposed_duration }} days</strong>
            </div>

            <div>
              <span>Current Status</span>
              <strong>{{ proposal.proposal_status }}</strong>
            </div>
          </div>

          <button
            class="view-job"
            @click="router.push(`/jobs/${proposal.job_id}`)"
          >
            View Job Details
          </button>
        </article>
      </section>
    </main>
  </div>
</template>

<style scoped>
* {
  box-sizing: border-box;
}

.page {
  min-height: 100vh;
  background: #f7f8fc;
  color: #191b38;
}

.navbar {
  min-height: 75px;
  padding: 16px 7%;
  background: white;
  border-bottom: 1px solid #ececf4;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.brand {
  color: #24205f;
  font-size: 23px;
  font-weight: 800;
  text-decoration: none;
}

.nav-links {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.nav-links a {
  color: #55566b;
  font-weight: 600;
  text-decoration: none;
}

.nav-links a.router-link-active {
  color: #5b4bdb;
}

.container {
  max-width: 1050px;
  margin: auto;
  padding: 50px 22px;
}

.heading {
  margin-bottom: 35px;
}

.eyebrow {
  color: #6555df;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 2px;
}

.heading h1 {
  font-size: 36px;
  margin: 12px 0;
}

.heading p:last-child {
  color: #777b8e;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.toolbar h2 {
  font-size: 22px;
}

button {
  padding: 12px 19px;
  border: 0;
  border-radius: 9px;
  background: #5b4bdb;
  color: white;
  font-weight: 700;
  cursor: pointer;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.proposal-list {
  display: grid;
  gap: 20px;
}

.proposal-card,
.empty,
.message {
  background: white;
  border: 1px solid #ececf4;
  border-radius: 15px;
  padding: 27px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
}

.proposal-id {
  color: #6555df;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1px;
}

.card-header h3 {
  color: #24205f;
  font-size: 21px;
  margin: 8px 0;
}

.status {
  padding: 8px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 800;
}

.pending {
  background: #fff4d6;
  color: #9a6700;
}

.accepted {
  background: #dcfce7;
  color: #15803d;
}

.rejected {
  background: #fee2e2;
  color: #b91c1c;
}

.cover-letter {
  color: #777b8e;
  line-height: 1.8;
  white-space: pre-wrap;
  margin: 20px 0;
}

.details {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  border-top: 1px solid #eee;
  padding-top: 20px;
}

.details div {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.details span {
  color: #88899a;
  font-size: 12px;
}

.details strong {
  color: #292943;
}

.view-job {
  margin-top: 22px;
}

.empty {
  text-align: center;
  padding: 55px 25px;
}

.empty-icon {
  font-size: 40px;
}

.empty h2 {
  color: #24205f;
}

.empty p,
.message {
  color: #777b8e;
  line-height: 1.7;
}

.alert {
  padding: 15px;
  border-radius: 9px;
}

.error {
  background: #fff0f0;
  color: #b42318;
}

@media (max-width: 650px) {
  .navbar {
    align-items: flex-start;
    flex-direction: column;
  }

  .container {
    padding: 30px 16px;
  }

  .heading h1 {
    font-size: 29px;
  }

  .details {
    grid-template-columns: 1fr;
  }

  .card-header {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
