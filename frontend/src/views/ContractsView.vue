
<script setup>
import { ref, onMounted } from 'vue'
import { apiRequest } from '../api'

const contracts = ref([])
const loading = ref(true)
const error = ref('')
const success = ref('')
const updatingId = ref(null)

async function loadContracts() {
  loading.value = true
  error.value = ''

  try {
    const data = await apiRequest('/contracts')
    contracts.value = data
  } catch (err) {
    error.value = err.message || 'Unable to load contracts.'
  } finally {
    loading.value = false
  }
}

async function updateStatus(contractId, status) {
  error.value = ''
  success.value = ''
  updatingId.value = contractId

  try {
    await apiRequest(`/contracts/${contractId}/status`, {
      method: 'PATCH',
      body: JSON.stringify({
        contract_status: status
      })
    })

    success.value = `Contract #${contractId} updated to ${status}.`
    await loadContracts()
  } catch (err) {
    error.value = err.message || 'Unable to update contract status.'
  } finally {
    updatingId.value = null
  }
}

function formatDate(value) {
  if (!value) return 'Not set'

  return new Date(value + 'T00:00:00').toLocaleDateString()
}

function formatAmount(value) {
  return '$' + Number(value).toFixed(2)
}

onMounted(loadContracts)
</script>

<template>
  <div class="contracts-page">
    <header class="page-header">
      <div>
        <h1>My Contracts</h1>
        <p>View and manage your freelance contracts.</p>
      </div>

      <button class="refresh-button" @click="loadContracts">
        Refresh
      </button>
    </header>

    <p v-if="error" class="message error-message">
      {{ error }}
    </p>

    <p v-if="success" class="message success-message">
      {{ success }}
    </p>

    <div v-if="loading" class="loading">
      Loading contracts...
    </div>

    <div v-else-if="contracts.length === 0" class="empty-state">
      <h2>No contracts yet</h2>
      <p>
        Your contracts will appear here when a proposal is accepted.
      </p>
    </div>

    <div v-else class="contracts-list">
      <article
        v-for="contract in contracts"
        :key="contract.contract_id"
        class="contract-card"
      >
        <div class="card-header">
          <h2>Contract #{{ contract.contract_id }}</h2>

          <span
            class="status"
            :class="contract.contract_status.toLowerCase()"
          >
            {{ contract.contract_status }}
          </span>
        </div>

        <div class="contract-details">
          <div>
            <span class="detail-label">Proposal ID</span>
            <strong>#{{ contract.proposal_id }}</strong>
          </div>

          <div>
            <span class="detail-label">Agreed Amount</span>
            <strong>{{ formatAmount(contract.agreed_amount) }}</strong>
          </div>

          <div>
            <span class="detail-label">Start Date</span>
            <strong>{{ formatDate(contract.start_date) }}</strong>
          </div>

          <div>
            <span class="detail-label">End Date</span>
            <strong>{{ formatDate(contract.end_date) }}</strong>
          </div>
        </div>

        <div class="actions">
          <span class="detail-label">Update status (job owner only)</span>

          <div class="action-buttons">
            <button
              class="action-button active-button"
              :disabled="
                updatingId === contract.contract_id ||
                contract.contract_status === 'Active'
              "
              @click="updateStatus(contract.contract_id, 'Active')"
            >
              Active
            </button>

            <button
              class="action-button completed-button"
              :disabled="
                updatingId === contract.contract_id ||
                contract.contract_status === 'Completed'
              "
              @click="updateStatus(contract.contract_id, 'Completed')"
            >
              Completed
            </button>

            <button
              class="action-button cancelled-button"
              :disabled="
                updatingId === contract.contract_id ||
                contract.contract_status === 'Cancelled'
              "
              @click="updateStatus(contract.contract_id, 'Cancelled')"
            >
              Cancelled
            </button>
          </div>

          <span
            v-if="updatingId === contract.contract_id"
            class="updating"
          >
            Updating...
          </span>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.contracts-page {
  max-width: 1000px;
  margin: 35px auto;
  padding: 20px;
  color: #222;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
  margin-bottom: 25px;
}

.page-header h1 {
  margin: 0 0 8px;
  font-size: 30px;
}

.page-header p {
  color: #666;
  margin: 0;
}

.refresh-button,
.action-button {
  border: none;
  border-radius: 6px;
  padding: 10px 16px;
  cursor: pointer;
  font-weight: 600;
}

.refresh-button {
  background: #2563eb;
  color: white;
}

.contracts-list {
  display: grid;
  gap: 20px;
}

.contract-card {
  border: 1px solid #ddd;
  border-radius: 10px;
  padding: 22px;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 22px;
}

.card-header h2 {
  margin: 0;
  font-size: 21px;
}

.status {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: bold;
}

.status.active {
  background: #dcfce7;
  color: #166534;
}

.status.completed {
  background: #dbeafe;
  color: #1e40af;
}

.status.cancelled {
  background: #fee2e2;
  color: #991b1b;
}

.contract-details {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 25px;
}

.contract-details div {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.detail-label {
  color: #777;
  font-size: 13px;
}

.actions {
  border-top: 1px solid #eee;
  padding-top: 18px;
}

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 10px;
}

.action-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.active-button {
  background: #dcfce7;
  color: #166534;
}

.completed-button {
  background: #dbeafe;
  color: #1e40af;
}

.cancelled-button {
  background: #fee2e2;
  color: #991b1b;
}

.message {
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 18px;
}

.error-message {
  background: #fee2e2;
  color: #991b1b;
}

.success-message {
  background: #dcfce7;
  color: #166534;
}

.loading,
.empty-state {
  text-align: center;
  padding: 45px 20px;
  color: #666;
}

.empty-state h2 {
  color: #333;
}

.updating {
  display: inline-block;
  margin-top: 10px;
  color: #666;
  font-size: 13px;
}

@media (max-width: 600px) {
  .page-header {
    align-items: flex-start;
  }

  .contract-details {
    grid-template-columns: 1fr;
  }

  .contract-card {
    padding: 16px;
  }
}
</style>
