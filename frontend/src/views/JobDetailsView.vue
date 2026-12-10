
<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const API = 'http://localhost:8000/api/v1'

const job = ref(null)
const loading = ref(true)
const submitting = ref(false)
const error = ref('')
const success = ref('')

const coverLetter = ref('')
const proposedAmount = ref('')
const proposedDuration = ref(7)

async function loadJob() {
  loading.value = true
  error.value = ''

  try {
    const response = await fetch(`${API}/jobs/${route.params.id}`)

    if (!response.ok) {
      throw new Error('Could not load this job.')
    }

    job.value = await response.json()
  } catch (err) {
    error.value = err.message || 'Unable to connect to the server.'
  } finally {
    loading.value = false
  }
}

async function submitProposal() {
  error.value = ''
  success.value = ''

  if (coverLetter.value.trim().length < 20) {
    error.value = 'Your cover letter must contain at least 20 characters.'
    return
  }

  if (Number(proposedAmount.value) <= 0 || Number(proposedDuration.value) <= 0) {
    error.value = 'Amount and duration must be greater than zero.'
    return
  }

  submitting.value = true

  try {
    const response = await fetch(`${API}/proposals`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        job_id: Number(route.params.id),
        cover_letter: coverLetter.value.trim(),
        proposed_amount: Number(proposedAmount.value),
        proposed_duration: Number(proposedDuration.value)
      })
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Could not submit your proposal.')
    }

    success.value = 'Your proposal was submitted successfully!'
    coverLetter.value = ''
    proposedAmount.value = ''
    proposedDuration.value = 7
  } catch (err) {
    error.value = err.message || 'Unable to connect to the server.'
  } finally {
    submitting.value = false
  }
}

onMounted(loadJob)
</script>

<template>
  <div class="page">
    <header class="topbar">
      <h2 @click="router.push('/dashboard')">FreelanceHub</h2>
      <button class="secondary" @click="router.push('/jobs')">
        Back to Jobs
      </button>
    </header>

    <main class="container">
      <div v-if="loading" class="message">Loading job details...</div>

      <div v-else-if="error && !job" class="alert error">
        {{ error }}
        <button class="secondary" @click="loadJob">Try Again</button>
      </div>

      <template v-else-if="job">
        <section class="job-card">
          <p class="eyebrow">JOB OPPORTUNITY</p>
          <h1>{{ job.title }}</h1>

          <span class="status">{{ job.job_status }}</span>

          <h3>Job Description</h3>
          <p class="description">{{ job.description }}</p>

          <div class="details">
            <div>
              <small>Budget</small>
              <strong>{{ job.budget_type }} · {{ job.budget }}</strong>
            </div>

            <div>
              <small>Experience Required</small>
              <strong>{{ job.experience_level_required }}</strong>
            </div>

            <div>
              <small>Deadline</small>
              <strong>{{ job.deadline }}</strong>
            </div>

            <div>
              <small>Job ID</small>
              <strong>#{{ job.job_id }}</strong>
            </div>
          </div>
        </section>

        <section class="proposal-card">
          <h2>Submit Your Proposal</h2>
          <p class="muted">
            Explain why you are a good fit for this project.
          </p>

          <div v-if="success" class="alert success">
            {{ success }}
          </div>

          <div v-if="error" class="alert error">
            {{ error }}
          </div>

          <form @submit.prevent="submitProposal">
            <label for="cover">Cover Letter</label>
            <textarea
              id="cover"
              v-model="coverLetter"
              rows="6"
              minlength="20"
              placeholder="Describe your experience and how you will complete this project..."
              required
            ></textarea>

            <label for="amount">Your Proposed Amount</label>
            <input
              id="amount"
              v-model="proposedAmount"
              type="number"
              min="0.01"
              step="0.01"
              placeholder="e.g. 500"
              required
            />

            <label for="duration">Estimated Duration (days)</label>
            <input
              id="duration"
              v-model="proposedDuration"
              type="number"
              min="1"
              required
            />

            <button
              class="primary"
              type="submit"
              :disabled="submitting || job.job_status !== 'Open'"
            >
              {{ submitting ? 'Submitting...' : 'Submit Proposal' }}
            </button>

            <p v-if="job.job_status !== 'Open'" class="muted">
              This job is not currently accepting proposals.
            </p>
          </form>
        </section>
      </template>
    </main>
  </div>
</template>

<style scoped>
* {
  box-sizing: border-box;
}

.page {
  min-height: 100vh;
  background: #f6f7fb;
  color: #191936;
}

.topbar {
  background: white;
  padding: 20px 7%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #eee;
}

.topbar h2 {
  color: #29245f;
  cursor: pointer;
  margin: 0;
}

.container {
  max-width: 950px;
  margin: 45px auto;
  padding: 0 20px;
}

.job-card,
.proposal-card {
  background: white;
  padding: 35px;
  border-radius: 18px;
  margin-bottom: 25px;
  border: 1px solid #ececf2;
}

.eyebrow {
  color: #6551d9;
  font-size: 12px;
  font-weight: bold;
  letter-spacing: 2px;
}

h1 {
  font-size: 34px;
  margin: 12px 0;
}

.status {
  display: inline-block;
  background: #dcfce7;
  color: #15803d;
  padding: 7px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: bold;
}

.description {
  color: #697386;
  line-height: 1.8;
  white-space: pre-wrap;
}

.details {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 25px;
  border-top: 1px solid #eee;
  margin-top: 25px;
  padding-top: 25px;
}

.details div {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.details small,
.muted {
  color: #818899;
}

.proposal-card h2 {
  margin-top: 0;
}

label {
  display: block;
  margin: 22px 0 9px;
  font-weight: 600;
}

input,
textarea {
  width: 100%;
  padding: 14px;
  border: 1px solid #d9dce5;
  border-radius: 9px;
  font: inherit;
  font-size: 15px;
}

textarea {
  resize: vertical;
}

input:focus,
textarea:focus {
  outline: 2px solid #ddd6fe;
  border-color: #6551d9;
}

button {
  padding: 13px 20px;
  border: 0;
  border-radius: 9px;
  cursor: pointer;
  font-weight: 600;
}

.primary {
  width: 100%;
  margin-top: 25px;
  background: #6049dc;
  color: white;
}

.primary:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.secondary {
  background: #eeeafd;
  color: #5140bd;
}

.alert {
  padding: 13px;
  border-radius: 9px;
  margin: 15px 0;
}

.success {
  color: #167344;
  background: #effcf4;
}

.error {
  color: #b42318;
  background: #fff0f0;
}

.message {
  padding: 30px;
  background: white;
  border-radius: 12px;
}

@media (max-width: 600px) {
  .job-card,
  .proposal-card {
    padding: 22px;
  }

  h1 {
    font-size: 27px;
  }

  .details {
    grid-template-columns: 1fr;
  }
}
</style>
