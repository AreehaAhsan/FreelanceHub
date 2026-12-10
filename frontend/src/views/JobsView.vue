
<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest } from '../api'

const router = useRouter()

const jobs = ref([])
const loading = ref(true)
const error = ref('')
const search = ref('')
const selectedExperience = ref('All')

const showCreateForm = ref(false)
const submitting = ref(false)
const createError = ref('')
const createSuccess = ref('')

const newJob = ref({
  title: '',
  description: '',
  budget_type: 'Fixed',
  budget: '',
  experience_level_required: 'Beginner',
  deadline: ''
})

async function loadJobs() {
  loading.value = true
  error.value = ''

  try {
    const result = await apiRequest('/jobs')
    jobs.value = Array.isArray(result) ? result : []
  } catch (err) {
    error.value = err.message || 'Could not load jobs.'
  } finally {
    loading.value = false
  }
}

const filteredJobs = computed(() => {
  return jobs.value.filter(job => {
    const searchText = search.value.toLowerCase()

    const matchesSearch =
      job.title?.toLowerCase().includes(searchText) ||
      job.description?.toLowerCase().includes(searchText)

    const matchesExperience =
      selectedExperience.value === 'All' ||
      job.experience_level_required === selectedExperience.value

    return matchesSearch && matchesExperience
  })
})

function formatDate(date) {
  if (!date) return 'Not specified'

  return new Date(date).toLocaleDateString('en-PK', {
    day: 'numeric',
    month: 'short',
    year: 'numeric'
  })
}

function viewJob(jobId) {
  router.push(`/jobs/${jobId}`)
}

function resetJobForm() {
  newJob.value = {
    title: '',
    description: '',
    budget_type: 'Fixed',
    budget: '',
    experience_level_required: 'Beginner',
    deadline: ''
  }
}

async function createJob() {
  createError.value = ''
  createSuccess.value = ''

  if (
    !newJob.value.title.trim() ||
    !newJob.value.description.trim() ||
    !newJob.value.deadline ||
    Number(newJob.value.budget) <= 0
  ) {
    createError.value =
      'Please complete all fields and enter a budget greater than zero.'
    return
  }

  submitting.value = true

  try {
    await apiRequest('/jobs', {
      method: 'POST',
      body: JSON.stringify({
        title: newJob.value.title.trim(),
        description: newJob.value.description.trim(),
        budget_type: newJob.value.budget_type,
        budget: Number(newJob.value.budget),
        experience_level_required: newJob.value.experience_level_required,
        deadline: newJob.value.deadline
      })
    })

    createSuccess.value = 'Your job has been posted successfully!'
    resetJobForm()
    showCreateForm.value = false
    await loadJobs()
  } catch (err) {
    createError.value =
      err.message || 'Could not post your job. Please try again.'
  } finally {
    submitting.value = false
  }
}

onMounted(loadJobs)
</script>

<template>
  <div class="jobs-page">
    <nav class="jobs-navbar">
      <router-link to="/dashboard" class="jobs-brand">
        FreelanceHub
      </router-link>

      <div class="jobs-nav-links">
        <router-link to="/dashboard">Dashboard</router-link>
        <router-link to="/jobs">Browse Jobs</router-link>
      </div>
    </nav>

    <main class="jobs-container">
      <section class="jobs-heading">
        <div class="jobs-heading-text">
          <p class="jobs-eyebrow">FIND YOUR NEXT OPPORTUNITY</p>
          <h1>Explore Freelance Jobs</h1>
          <p>Discover projects that match your skills and experience.</p>
        </div>

        <button
          class="create-job-button"
          @click="showCreateForm = !showCreateForm"
        >
          {{ showCreateForm ? 'Close Form' : '+ Post a Job' }}
        </button>
      </section>

      <section v-if="showCreateForm" class="create-job-panel">
        <h2>Post a New Job</h2>
        <p class="form-intro">
          Enter the project details below to publish your opportunity.
        </p>

        <form @submit.prevent="createJob">
          <label for="job-title">Job Title</label>
          <input
            id="job-title"
            v-model="newJob.title"
            type="text"
            minlength="3"
            maxlength="150"
            placeholder="e.g. Build a Full Stack Website"
            required
          />

          <label for="job-description">Job Description</label>
          <textarea
            id="job-description"
            v-model="newJob.description"
            minlength="10"
            rows="5"
            placeholder="Describe the project, requirements and expected work..."
            required
          ></textarea>

          <div class="form-row">
            <div>
              <label for="budget-type">Budget Type</label>
              <select id="budget-type" v-model="newJob.budget_type">
                <option value="Fixed">Fixed</option>
                <option value="Hourly">Hourly</option>
              </select>
            </div>

            <div>
              <label for="job-budget">Budget</label>
              <input
                id="job-budget"
                v-model="newJob.budget"
                type="number"
                min="0.01"
                step="0.01"
                placeholder="e.g. 500"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div>
              <label for="experience">Required Experience</label>
              <select
                id="experience"
                v-model="newJob.experience_level_required"
              >
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Expert">Expert</option>
              </select>
            </div>

            <div>
              <label for="deadline">Application Deadline</label>
              <input
                id="deadline"
                v-model="newJob.deadline"
                type="date"
                required
              />
            </div>
          </div>

          <p v-if="createError" class="form-error">
            {{ createError }}
          </p>

          <button
            type="submit"
            class="submit-job-button"
            :disabled="submitting"
          >
            {{ submitting ? 'Posting...' : 'Publish Job' }}
          </button>
        </form>
      </section>

      <p v-if="createSuccess" class="form-success">
        {{ createSuccess }}
      </p>

      <section class="jobs-filters">
        <input
          v-model="search"
          type="search"
          placeholder="Search jobs by title or description..."
        />

        <select v-model="selectedExperience">
          <option value="All">All experience levels</option>
          <option value="Beginner">Beginner</option>
          <option value="Intermediate">Intermediate</option>
          <option value="Expert">Expert</option>
        </select>

        <button @click="loadJobs" :disabled="loading">
          Refresh
        </button>
      </section>

      <div v-if="loading" class="jobs-message">
        Loading available jobs...
      </div>

      <div v-else-if="error" class="jobs-error">
        {{ error }}
        <button @click="loadJobs">Try Again</button>
      </div>

      <section v-else>
        <div class="jobs-results-heading">
          <h2>Available Opportunities</h2>
          <span>{{ filteredJobs.length }} jobs found</span>
        </div>

        <div v-if="filteredJobs.length === 0" class="jobs-empty">
          <div class="empty-icon">🔎</div>
          <h3>No jobs found</h3>
          <p>
            There are currently no matching jobs.
            Try another search or check again later.
          </p>
        </div>

        <div v-else class="jobs-grid">
          <article
            v-for="job in filteredJobs"
            :key="job.job_id"
            class="job-card"
          >
            <div class="job-card-top">
              <span class="job-category">
                {{ job.budget_type }}
              </span>

              <span
                class="job-status"
                :class="{ 'closed-status': job.job_status !== 'Open' }"
              >
                {{ job.job_status }}
              </span>
            </div>

            <h3>{{ job.title }}</h3>

            <p class="job-description">
              {{ job.description }}
            </p>

            <div class="job-details">
              <div>
                <span>Budget</span>
                <strong>
                  {{ job.budget_type }} ·
                  {{ Number(job.budget).toLocaleString() }}
                </strong>
              </div>

              <div>
                <span>Experience</span>
                <strong>{{ job.experience_level_required }}</strong>
              </div>

              <div>
                <span>Deadline</span>
                <strong>{{ formatDate(job.deadline) }}</strong>
              </div>

              <div>
                <span>Job ID</span>
                <strong>#{{ job.job_id }}</strong>
              </div>
            </div>

            <button
              class="job-action"
              :disabled="job.job_status !== 'Open'"
              @click="viewJob(job.job_id)"
            >
              {{
                job.job_status === 'Open'
                  ? 'View Opportunity'
                  : 'Unavailable'
              }}
            </button>
          </article>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.jobs-page {
  min-height: 100vh;
  background: #f7f8fc;
}

.jobs-navbar {
  height: 75px;
  padding: 0 7%;
  background: white;
  border-bottom: 1px solid #ececf4;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.jobs-brand {
  color: #24205f;
  font-size: 23px;
  font-weight: 800;
}

.jobs-nav-links {
  display: flex;
  gap: 25px;
}

.jobs-nav-links a {
  color: #55566b;
  font-weight: 600;
}

.jobs-nav-links a.router-link-active {
  color: #5b4bdb;
}

.jobs-container {
  max-width: 1160px;
  margin: auto;
  padding: 55px 25px;
}

.jobs-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  margin-bottom: 30px;
}

.jobs-heading-text {
  flex: 1;
}

.jobs-eyebrow {
  color: #6555df;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 2px;
}

.jobs-heading h1 {
  color: #191b38;
  font-size: 36px;
  margin: 12px 0;
}

.jobs-heading-text > p:last-child {
  color: #777b8e;
}

.create-job-button,
.submit-job-button {
  padding: 14px 24px;
  background: #5b4bdb;
  color: white;
  border: 0;
  border-radius: 9px;
  font-weight: 700;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.2s;
}

.create-job-button:hover,
.submit-job-button:hover {
  background: #4636c4;
}

.create-job-panel {
  background: white;
  border: 1px solid #ececf4;
  border-radius: 14px;
  padding: 28px;
  margin-bottom: 30px;
  box-shadow: 0 5px 20px #25245a08;
}

.create-job-panel h2 {
  color: #24205f;
  margin: 0 0 8px;
}

.form-intro {
  color: #777b8e;
  margin-bottom: 22px;
}

.create-job-panel form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.create-job-panel label {
  color: #292943;
  font-size: 14px;
  font-weight: 700;
  margin-top: 8px;
}

.create-job-panel input,
.create-job-panel select,
.create-job-panel textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 13px;
  border: 1px solid #dedfea;
  border-radius: 8px;
  background: white;
  font: inherit;
}

.create-job-panel textarea {
  resize: vertical;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
}

.form-row > div {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.submit-job-button {
  margin-top: 15px;
}

.submit-job-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.form-error {
  color: #b91c1c;
}

.form-success {
  padding: 14px;
  background: #dcfce7;
  color: #15803d;
  border-radius: 9px;
  margin-bottom: 20px;
}

.jobs-filters {
  display: flex;
  gap: 13px;
  margin-bottom: 35px;
}

.jobs-filters input,
.jobs-filters select {
  min-width: 0;
  padding: 14px;
  border: 1px solid #dedfea;
  border-radius: 9px;
  background: white;
  font-size: 14px;
}

.jobs-filters input {
  flex: 1;
}

.jobs-filters button,
.jobs-error button {
  padding: 12px 20px;
  background: #5b4bdb;
  color: white;
  border: 0;
  border-radius: 9px;
  font-weight: 700;
  cursor: pointer;
}

.jobs-results-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.jobs-results-heading h2 {
  color: #191b38;
  font-size: 23px;
}

.jobs-results-heading span {
  color: #777b8e;
  font-size: 14px;
}

.jobs-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22px;
}

.job-card {
  padding: 25px;
  background: white;
  border: 1px solid #ececf4;
  border-radius: 14px;
  box-shadow: 0 5px 20px #25245a08;
}

.job-card-top {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.job-category,
.job-status {
  padding: 6px 11px;
  border-radius: 20px;
  background: #eeeaff;
  color: #5142c8;
  font-size: 12px;
  font-weight: 700;
}

.job-status {
  background: #dcfce7;
  color: #15803d;
}

.job-status.closed-status {
  background: #fee2e2;
  color: #b91c1c;
}

.job-card h3 {
  color: #24205f;
  font-size: 20px;
  margin: 20px 0 10px;
}

.job-description {
  color: #777b8e;
  line-height: 1.7;
  min-height: 65px;
  white-space: pre-line;
}

.job-details {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
  padding: 20px 0;
  margin-top: 15px;
  border-top: 1px solid #eeeef4;
}

.job-details div {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.job-details span {
  color: #88899a;
  font-size: 12px;
}

.job-details strong {
  color: #292943;
  font-size: 14px;
}

.job-action {
  width: 100%;
  padding: 13px;
  border: 0;
  border-radius: 9px;
  background: #5b4bdb;
  color: white;
  font-weight: 700;
  cursor: pointer;
}

.job-action:disabled {
  background: #b9b7c8;
  cursor: not-allowed;
}

.jobs-message,
.jobs-empty,
.jobs-error {
  padding: 45px 20px;
  text-align: center;
  background: white;
  border-radius: 14px;
  color: #777b8e;
}

.jobs-empty h3 {
  color: #24205f;
  margin: 12px 0;
}

.empty-icon {
  font-size: 35px;
}

.jobs-error {
  color: #b91c1c;
}

@media (max-width: 700px) {
  .jobs-container {
    padding: 30px 16px;
  }

  .jobs-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .jobs-heading h1 {
    font-size: 28px;
  }

  .create-job-button {
    align-self: flex-start;
  }

  .jobs-filters,
  .form-row {
    flex-direction: column;
    display: flex;
  }

  .jobs-grid {
    grid-template-columns: 1fr;
  }

  .jobs-navbar {
    padding: 0 16px;
  }

  .jobs-nav-links {
    gap: 12px;
    font-size: 13px;
  }
}
</style>
