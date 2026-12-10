
<script setup>
import { ref, onMounted } from 'vue'
import { apiRequest } from '../api'

const proposals = ref([])
const loading = ref(true)
const error = ref('')
const success = ref('')
const processingId = ref(null)

async function loadProposals() {
  loading.value = true
  error.value = ''

  try {
    proposals.value = await apiRequest('/proposals/received')
  } catch (err) {
    error.value = err.message || 'Could not load received proposals.'
  } finally {
    loading.value = false
  }
}

async function updateProposal(proposalId, action) {
  const actionLabel = action === 'accept' ? 'accept' : 'reject'

  if (!confirm(`Are you sure you want to ${actionLabel} proposal #${proposalId}?`)) {
    return
  }

  processingId.value = proposalId
  error.value = ''
  success.value = ''

  try {
    await apiRequest(`/proposals/${proposalId}/${action}`, {
      method: 'PATCH'
    })

    success.value = `Proposal #${proposalId} was ${actionLabel}ed successfully.`
    await loadProposals()
  } catch (err) {
    error.value = err.message || `Could not ${actionLabel} proposal.`
  } finally {
    processingId.value = null
  }
}

onMounted(loadProposals)
</script>

<template>
  <div class="received-page">
    <nav class="topbar">
      <router-link to="/dashboard" class="brand">FreelanceHub</router-link>
      <router-link to="/dashboard" class="back-link">← Dashboard</router-link>
    </nav>

    <main class="container">
      <section class="heading">
        <p class="eyebrow">CLIENT WORKSPACE</p>
        <h1>Received Proposals</h1>
        <p>Review offers submitted by freelancers for your jobs.</p>
      </section>

      <div v-if="loading" class="message">
        Loading proposals...
      </div>

      <div v-else-if="error && proposals.length === 0" class="alert error">
        {{ error }}
        <button class="retry-btn" @click="loadProposals">Try Again</button>
      </div>

      <template v-else>
        <div v-if="error" class="alert error">{{ error }}</div>
        <div v-if="success" class="alert success">{{ success }}</div>

        <div class="summary">
          <strong>{{ proposals.length }}</strong>
          <span>proposals received</span>
        </div>

        <div v-if="proposals.length === 0" class="empty">
          <h2>No proposals yet</h2>
          <p>Proposals submitted for your jobs will appear here.</p>
        </div>

        <div v-else class="proposal-list">
          <article
            v-for="proposal in proposals"
            :key="proposal.proposal_id"
            class="proposal-card"
          >
            <div class="card-top">
              <div>
                <p class="proposal-number">
                  PROPOSAL #{{ proposal.proposal_id }}
                </p>
                <h2>Job #{{ proposal.job_id }}</h2>
                <p class="freelancer">
                  Freelancer ID: {{ proposal.freelancer_id }}
                </p>
              </div>

              <span
                class="status"
                :class="proposal.proposal_status.toLowerCase()"
              >
                {{ proposal.proposal_status }}
              </span>
            </div>

            <div class="cover-letter">
              <h3>Cover Letter</h3>
              <p>{{ proposal.cover_letter }}</p>
            </div>

            <div class="details">
              <div>
                <span>Proposed Amount</span>
                <strong>${{ Number(proposal.proposed_amount).toFixed(2) }}</strong>
              </div>

              <div>
                <span>Duration</span>
                <strong>{{ proposal.proposed_duration }} days</strong>
              </div>
            </div>

            <div
              v-if="proposal.proposal_status === 'Pending'"
              class="actions"
            >
              <button
                class="accept-btn"
                :disabled="processingId !== null"
                @click="updateProposal(proposal.proposal_id, 'accept')"
              >
                {{ processingId === proposal.proposal_id ? 'Processing...' : 'Accept Proposal' }}
              </button>

              <button
                class="reject-btn"
                :disabled="processingId !== null"
                @click="updateProposal(proposal.proposal_id, 'reject')"
              >
                Reject
              </button>
            </div>
          </article>
        </div>
      </template>
    </main>
  </div>
</template>

<style scoped>
.received-page {
  min-height: 100vh;
  background: #f6f7fb;
  color: #20213a;
  font-family: Arial, sans-serif;
}

.topbar {
  height: 70px;
  background: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 8%;
  border-bottom: 1px solid #e9e9ef;
}

.brand {
  font-size: 23px;
  font-weight: 800;
  color: #28234f;
  text-decoration: none;
}

.back-link {
  color: #6046d8;
  font-weight: 600;
  text-decoration: none;
}

.container {
  max-width: 1050px;
  margin: 45px auto;
  padding: 0 22px;
}

.heading {
  margin-bottom: 30px;
}

.eyebrow {
  color: #6046d8;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1.5px;
}

.heading h1 {
  font-size: 34px;
  margin: 10px 0;
}

.heading > p:last-child {
  color: #777b8c;
}

.summary {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 22px;
  display: flex;
  gap: 10px;
  align-items: center;
}

.summary strong {
  font-size: 25px;
  color: #6046d8;
}

.summary span {
  color: #777b8c;
}

.proposal-list {
  display: grid;
  gap: 20px;
}

.proposal-card {
  background: white;
  border: 1px solid #e8e8ef;
  border-radius: 14px;
  padding: 25px;
  box-shadow: 0 3px 12px rgba(20, 20, 50, 0.04);
}

.card-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 15px;
}

.proposal-number {
  color: #6046d8;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1px;
}

.card-top h2 {
  margin: 7px 0;
}

.freelancer {
  color: #777b8c;
  font-size: 14px;
}

.status {
  padding: 7px 13px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
}

.status.pending {
  background: #fff3d9;
  color: #9b6900;
}

.status.accepted {
  background: #e1f7e9;
  color: #188044;
}

.status.rejected {
  background: #ffe7e7;
  color: #bd3636;
}

.cover-letter {
  margin: 22px 0;
  padding: 18px;
  background: #f8f8fc;
  border-radius: 9px;
}

.cover-letter h3 {
  margin-top: 0;
  font-size: 15px;
}

.cover-letter p {
  color: #666b7b;
  line-height: 1.7;
  white-space: pre-wrap;
}

.details {
  display: flex;
  gap: 55px;
  padding: 15px 0;
  border-top: 1px solid #eeeeF3;
}

.details div {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.details span {
  font-size: 13px;
  color: #858898;
}

.details strong {
  font-size: 19px;
}

.actions {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

.actions button,
.retry-btn {
  border: 0;
  border-radius: 8px;
  padding: 12px 20px;
  font-weight: 700;
  cursor: pointer;
}

.actions button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.accept-btn {
  background: #6046d8;
  color: white;
}

.reject-btn {
  background: #ffe9e9;
  color: #bb3434;
}

.message,
.empty,
.alert {
  background: white;
  padding: 25px;
  border-radius: 12px;
}

.empty {
  text-align: center;
}

.empty p {
  color: #777b8c;
}

.alert {
  margin-bottom: 15px;
}

.error {
  color: #b42323;
  background: #fff0f0;
}

.success {
  color: #16783b;
  background: #e9f9ee;
}

.retry-btn {
  display: block;
  margin-top: 12px;
  background: #6046d8;
  color: white;
}

@media (max-width: 600px) {
  .topbar {
    padding: 0 5%;
  }

  .heading h1 {
    font-size: 27px;
  }

  .proposal-card {
    padding: 17px;
  }

  .details {
    gap: 25px;
  }

  .actions {
    flex-direction: column;
  }
}
</style>
