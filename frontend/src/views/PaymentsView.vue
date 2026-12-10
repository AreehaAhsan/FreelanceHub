
<script setup>
import { ref, computed, onMounted } from 'vue'
import { apiRequest } from '../api'

const payments = ref([])
const contracts = ref([])
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const success = ref('')

const form = ref({
  contract_id: '',
  amount: '',
  payment_method: 'Card',
  transaction_reference: ''
})

const eligibleContracts = computed(() => {
  return contracts.value.filter(contract =>
    ['Active', 'Completed'].includes(contract.contract_status)
  )
})

async function loadData() {
  loading.value = true
  error.value = ''

  try {
    const [paymentData, contractData] = await Promise.all([
      apiRequest('/payments'),
      apiRequest('/contracts')
    ])

    payments.value = paymentData
    contracts.value = contractData
  } catch (err) {
    error.value = err.message || 'Unable to load payment information.'
  } finally {
    loading.value = false
  }
}

async function createPayment() {
  error.value = ''
  success.value = ''

  if (!form.value.contract_id || !form.value.amount) {
    error.value = 'Please select a contract and enter an amount.'
    return
  }

  if (Number(form.value.amount) <= 0) {
    error.value = 'Payment amount must be greater than zero.'
    return
  }

  saving.value = true

  try {
    await apiRequest('/payments', {
      method: 'POST',
      body: JSON.stringify({
        contract_id: Number(form.value.contract_id),
        amount: Number(form.value.amount),
        payment_method: form.value.payment_method,
        transaction_reference:
          form.value.transaction_reference.trim() || null
      })
    })

    success.value = 'Payment record created successfully.'

    form.value = {
      contract_id: '',
      amount: '',
      payment_method: 'Card',
      transaction_reference: ''
    }

    await loadData()
  } catch (err) {
    error.value = err.message || 'Unable to create payment.'
  } finally {
    saving.value = false
  }
}

function formatAmount(value) {
  return '$' + Number(value).toFixed(2)
}

onMounted(loadData)
</script>

<template>
  <main class="payments-page">
    <header class="page-header">
      <div>
        <h1>My Payments</h1>
        <p>Record and view payments associated with your contracts.</p>
      </div>

      <button class="refresh-button" @click="loadData" :disabled="loading">
        Refresh
      </button>
    </header>

    <p v-if="error" class="message error-message">{{ error }}</p>
    <p v-if="success" class="message success-message">{{ success }}</p>

    <div v-if="loading" class="loading">
      Loading payments...
    </div>

    <template v-else>
      <section class="payment-form">
        <h2>Record a Payment</h2>
        <p class="section-description">
          Job owners can record payments for active or completed contracts.
        </p>

        <form @submit.prevent="createPayment">
          <div class="form-group">
            <label for="contract">Eligible Contract</label>

            <select
              id="contract"
              v-model="form.contract_id"
              required
            >
              <option value="" disabled>Select a contract</option>

              <option
                v-for="contract in eligibleContracts"
                :key="contract.contract_id"
                :value="String(contract.contract_id)"
              >
                Contract #{{ contract.contract_id }}
                — {{ formatAmount(contract.agreed_amount) }}
                ({{ contract.contract_status }})
              </option>
            </select>

            <small v-if="eligibleContracts.length === 0">
              No active or completed contracts are available.
            </small>
          </div>

          <div class="form-group">
            <label for="amount">Payment Amount ($)</label>

            <input
              id="amount"
              v-model="form.amount"
              type="number"
              min="0.01"
              step="0.01"
              placeholder="Enter payment amount"
              required
            />
          </div>

          <div class="form-group">
            <label for="method">Payment Method</label>

            <select id="method" v-model="form.payment_method">
              <option value="Card">Card</option>
              <option value="Bank Transfer">Bank Transfer</option>
              <option value="Wallet">Wallet</option>
            </select>
          </div>

          <div class="form-group">
            <label for="reference">
              Transaction Reference (Optional)
            </label>

            <input
              id="reference"
              v-model="form.transaction_reference"
              type="text"
              maxlength="100"
              placeholder="Enter transaction reference"
            />
          </div>

          <button
            class="submit-button"
            type="submit"
            :disabled="saving || eligibleContracts.length === 0"
          >
            {{ saving ? 'Saving...' : 'Record Payment' }}
          </button>
        </form>
      </section>

      <section class="history-section">
        <h2>Payment History</h2>

        <div v-if="payments.length === 0" class="empty-state">
          No payment records found.
        </div>

        <div v-else class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Payment ID</th>
                <th>Contract ID</th>
                <th>Amount</th>
                <th>Method</th>
                <th>Status</th>
                <th>Reference</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="payment in payments" :key="payment.payment_id">
                <td>#{{ payment.payment_id }}</td>
                <td>#{{ payment.contract_id }}</td>
                <td>{{ formatAmount(payment.amount) }}</td>
                <td>{{ payment.payment_method }}</td>
                <td>
                  <span
                    class="status"
                    :class="payment.payment_status.toLowerCase()"
                  >
                    {{ payment.payment_status }}
                  </span>
                </td>
                <td>{{ payment.transaction_reference || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </main>
</template>

<style scoped>
.payments-page {
  max-width: 1100px;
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

.page-header p,
.section-description {
  color: #666;
  margin: 0;
}

.refresh-button,
.submit-button {
  border: none;
  border-radius: 6px;
  padding: 11px 17px;
  cursor: pointer;
  font-weight: 600;
  background: #2563eb;
  color: white;
}

.payment-form {
  background: white;
  border: 1px solid #ddd;
  border-radius: 10px;
  padding: 24px;
  margin-bottom: 30px;
}

.payment-form h2,
.history-section h2 {
  margin-top: 0;
}

.payment-form .section-description {
  margin-bottom: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-bottom: 17px;
}

.form-group label {
  font-weight: 600;
  font-size: 14px;
}

.form-group input,
.form-group select {
  padding: 12px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 15px;
}

.form-group small {
  color: #777;
}

.submit-button:disabled,
.refresh-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.history-section {
  background: white;
  border: 1px solid #ddd;
  border-radius: 10px;
  padding: 24px;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

th,
td {
  padding: 14px 12px;
  border-bottom: 1px solid #eee;
  white-space: nowrap;
}

th {
  background: #f8fafc;
  font-size: 14px;
}

.status {
  padding: 5px 10px;
  border-radius: 15px;
  font-size: 12px;
  font-weight: bold;
}

.status.pending {
  background: #fef3c7;
  color: #92400e;
}

.status.completed {
  background: #dcfce7;
  color: #166534;
}

.status.failed {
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
  padding: 30px;
  text-align: center;
  color: #666;
}

@media (max-width: 600px) {
  .page-header {
    align-items: flex-start;
  }

  .payment-form,
  .history-section {
    padding: 16px;
  }
}
</style>
