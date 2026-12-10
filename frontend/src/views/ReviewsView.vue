
<script setup>
import { ref, onMounted } from 'vue'
import { apiRequest } from '../api'

const givenReviews = ref([])
const receivedReviews = ref([])
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const success = ref('')

const form = ref({
  contract_id: '',
  reviewee_id: '',
  rating: 5,
  comment: ''
})

async function loadReviews() {
  loading.value = true
  error.value = ''

  try {
    const [given, received] = await Promise.all([
      apiRequest('/reviews/my'),
      apiRequest('/reviews/received')
    ])

    givenReviews.value = given
    receivedReviews.value = received
  } catch (err) {
    error.value = err.message || 'Unable to load reviews.'
  } finally {
    loading.value = false
  }
}

async function submitReview() {
  error.value = ''
  success.value = ''

  if (!form.value.contract_id || !form.value.reviewee_id) {
    error.value = 'Please enter the contract ID and reviewee user ID.'
    return
  }

  saving.value = true

  try {
    await apiRequest('/reviews', {
      method: 'POST',
      body: JSON.stringify({
        contract_id: Number(form.value.contract_id),
        reviewee_id: Number(form.value.reviewee_id),
        rating: Number(form.value.rating),
        comment: form.value.comment.trim() || null
      })
    })

    success.value = 'Review submitted successfully.'

    form.value = {
      contract_id: '',
      reviewee_id: '',
      rating: 5,
      comment: ''
    }

    await loadReviews()
  } catch (err) {
    error.value = err.message || 'Unable to submit review.'
  } finally {
    saving.value = false
  }
}


onMounted(loadReviews)
</script>

<template>
  <main class="reviews-page">
    <header class="page-header">
      <div>
        <h1>My Reviews</h1>
        <p>Share feedback and see what others say about your work.</p>
      </div>

      <button class="refresh-button" @click="loadReviews">
        Refresh
      </button>
    </header>

    <p v-if="error" class="message error">{{ error }}</p>
    <p v-if="success" class="message success">{{ success }}</p>

    <div v-if="loading" class="empty-state">
      Loading reviews...
    </div>

    <template v-else>
      <section class="review-form">
        <h2>Write a Review</h2>
        <p class="description">
          Reviews can only be submitted for completed contracts.
        </p>

        <form @submit.prevent="submitReview">
          <div class="form-group">
            <label for="contract">Contract ID</label>
            <input
              id="contract"
              v-model="form.contract_id"
              type="number"
              min="1"
              placeholder="Enter contract ID"
              required
            />
          </div>

          <div class="form-group">
            <label for="reviewee">Other Participant's User ID</label>
            <input
              id="reviewee"
              v-model="form.reviewee_id"
              type="number"
              min="1"
              placeholder="Enter participant user ID"
              required
            />
          </div>

          <div class="form-group">
            <label for="rating">Rating</label>
            <select id="rating" v-model.number="form.rating">
              <option :value="5">5 - Excellent</option>
              <option :value="4">4 - Very Good</option>
              <option :value="3">3 - Good</option>
              <option :value="2">2 - Fair</option>
              <option :value="1">1 - Poor</option>
            </select>
          </div>

          <div class="form-group">
            <label for="comment">Comment (Optional)</label>
            <textarea
              id="comment"
              v-model="form.comment"
              rows="4"
              placeholder="Write your feedback..."
            ></textarea>
          </div>

          <button class="submit-button" type="submit" :disabled="saving">
            {{ saving ? 'Submitting...' : 'Submit Review' }}
          </button>
        </form>
      </section>

      <section class="reviews-section">
        <h2>Reviews Given</h2>

        <div v-if="givenReviews.length === 0" class="empty-state">
          You haven't submitted any reviews yet.
        </div>

        <article
          v-for="review in givenReviews"
          :key="review.review_id"
          class="review-card"
        >
          <div class="review-heading">
            <strong>Review #{{ review.review_id }}</strong>
            <span class="rating">{{ '★'.repeat(review.rating) }}{{ '☆'.repeat(5 - review.rating) }}</span>
          </div>
          <p>Contract #{{ review.contract_id }}</p>
          <p>Reviewed user: #{{ review.reviewee_id }}</p>
          <p v-if="review.comment">{{ review.comment }}</p>
        </article>
      </section>

      <section class="reviews-section">
        <h2>Reviews Received</h2>

        <div v-if="receivedReviews.length === 0" class="empty-state">
          You haven't received any reviews yet.
        </div>

        <article
          v-for="review in receivedReviews"
          :key="review.review_id"
          class="review-card"
        >
          <div class="review-heading">
            <strong>Review #{{ review.review_id }}</strong>
            <span class="rating">{{ '★'.repeat(review.rating) }}{{ '☆'.repeat(5 - review.rating) }}</span>
          </div>
          <p>Contract #{{ review.contract_id }}</p>
          <p>Reviewer: #{{ review.reviewer_id }}</p>
          <p v-if="review.comment">{{ review.comment }}</p>
        </article>
      </section>
    </template>
  </main>
</template>

<style scoped>
.reviews-page {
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

.page-header p,
.description {
  color: #666;
}

.refresh-button,
.submit-button {
  padding: 11px 17px;
  border: none;
  border-radius: 6px;
  background: #2563eb;
  color: white;
  font-weight: 600;
  cursor: pointer;
}

.review-form,
.reviews-section {
  background: white;
  border: 1px solid #ddd;
  border-radius: 10px;
  padding: 24px;
  margin-bottom: 25px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-bottom: 17px;
}

.form-group label {
  font-weight: 600;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 12px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font: inherit;
}

.submit-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.review-card {
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 17px;
  margin-top: 14px;
}

.review-heading {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.rating {
  color: #d97706;
  letter-spacing: 2px;
}

.review-card p {
  color: #555;
}

.empty-state {
  padding: 25px;
  text-align: center;
  color: #777;
}

.message {
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 18px;
}

.error {
  background: #fee2e2;
  color: #991b1b;
}

.success {
  background: #dcfce7;
  color: #166534;
}
</style>
