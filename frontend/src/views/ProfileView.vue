
<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest } from '../api'

const router = useRouter()

const profile = ref(null)
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const success = ref('')

const form = ref({
  title: 'Full Stack Developer',
  bio: 'I am a motivated freelancer interested in building quality web applications and delivering reliable solutions to clients.',
  hourly_rate: 15,
  experience_level: 'Intermediate'
})

async function loadProfile() {
  loading.value = true
  error.value = ''

  try {
    const user = await apiRequest('/auth/me')
    profile.value = await apiRequest(`/freelancers/${user.user_id}`)

    form.value = {
      title: profile.value.title,
      bio: profile.value.bio || '',
      hourly_rate: profile.value.hourly_rate,
      experience_level: profile.value.experience_level
    }
  } catch (err) {
    if (
      err.message?.includes('404') ||
      err.message?.toLowerCase().includes('not found')
    ) {
      profile.value = null
    } else {
      error.value = err.message || 'Could not load your profile.'
    }
  } finally {
    loading.value = false
  }
}

async function saveProfile() {
  saving.value = true
  error.value = ''
  success.value = ''

  try {
    const payload = {
      title: form.value.title,
      bio: form.value.bio || null,
      hourly_rate: Number(form.value.hourly_rate),
      experience_level: form.value.experience_level
    }

    if (profile.value) {
      profile.value = await apiRequest('/freelancers/me', {
        method: 'PUT',
        body: JSON.stringify(payload)
      })

      success.value = 'Your freelancer profile has been updated!'
    } else {
      profile.value = await apiRequest('/freelancers/profile', {
        method: 'POST',
        body: JSON.stringify(payload)
      })

      success.value = 'Your freelancer profile has been created successfully!'
    }
  } catch (err) {
    error.value = err.message || 'Could not save your profile.'
  } finally {
    saving.value = false
  }
}

async function logout() {
  try {
    await apiRequest('/auth/logout', { method: 'POST' })
  } finally {
    router.push('/login')
  }
}

onMounted(loadProfile)
</script>

<template>
  <div class="profile-page">
    <nav class="profile-navbar">
      <router-link to="/dashboard" class="profile-brand">
        FreelanceHub
      </router-link>

      <div class="profile-nav-links">
        <router-link to="/dashboard">Dashboard</router-link>
        <router-link to="/jobs">Browse Jobs</router-link>
        <button @click="logout">Logout</button>
      </div>
    </nav>

    <main class="profile-container">
      <section class="profile-heading">
        <p>BUILD YOUR FREELANCE CAREER</p>
        <h1>Freelancer Profile</h1>
        <span>
          Introduce yourself and tell clients about your expertise.
        </span>
      </section>

      <div v-if="loading" class="profile-message">
        Loading your profile...
      </div>

      <form v-else class="profile-form" @submit.prevent="saveProfile">
        <div v-if="profile" class="profile-existing">
          Your freelancer profile already exists. You can update it below.
        </div>

        <div v-else class="profile-existing">
          Complete this profile before submitting job proposals.
        </div>

        <div class="profile-field">
          <label for="title">Professional Title</label>
          <input
            id="title"
            v-model="form.title"
            type="text"
            minlength="2"
            maxlength="100"
            placeholder="e.g. Full Stack Developer"
            required
          />
        </div>

        <div class="profile-field">
          <label for="bio">Professional Bio</label>
          <textarea
            id="bio"
            v-model="form.bio"
            rows="5"
            placeholder="Describe your experience and skills..."
          ></textarea>
        </div>

        <div class="profile-field">
          <label for="hourly-rate">Hourly Rate</label>
          <input
            id="hourly-rate"
            v-model.number="form.hourly_rate"
            type="number"
            min="0.01"
            step="0.01"
            required
          />
        </div>

        <div class="profile-field">
          <label for="experience">Experience Level</label>
          <select id="experience" v-model="form.experience_level" required>
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Expert">Expert</option>
          </select>
        </div>

        <p v-if="error" class="profile-error">{{ error }}</p>
        <p v-if="success" class="profile-success">{{ success }}</p>

        <button class="profile-submit" type="submit" :disabled="saving">
          {{
            saving
              ? 'Saving...'
              : profile
                ? 'Update Profile'
                : 'Create Freelancer Profile'
          }}
        </button>

        <router-link to="/jobs" class="profile-back">
          Continue to Browse Jobs →
        </router-link>
      </form>
    </main>
  </div>
</template>

<style scoped>
.profile-page {
  min-height: 100vh;
  background: #f7f8fc;
}

.profile-navbar {
  min-height: 75px;
  padding: 0 7%;
  background: white;
  border-bottom: 1px solid #ececf4;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.profile-brand {
  color: #24205f;
  font-size: 23px;
  font-weight: 800;
}

.profile-nav-links {
  display: flex;
  align-items: center;
  gap: 23px;
}

.profile-nav-links a {
  color: #55566b;
  font-weight: 600;
}

.profile-nav-links button {
  background: #5b4bdb;
  color: white;
  border: 0;
  border-radius: 8px;
  padding: 10px 18px;
  cursor: pointer;
  font-weight: 700;
}

.profile-container {
  max-width: 760px;
  margin: auto;
  padding: 45px 20px;
}

.profile-heading {
  margin-bottom: 25px;
}

.profile-heading p {
  color: #6555df;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 2px;
}

.profile-heading h1 {
  color: #191b38;
  font-size: 34px;
  margin: 10px 0;
}

.profile-heading span {
  color: #777b8e;
}

.profile-form {
  background: white;
  padding: 32px;
  border: 1px solid #ececf4;
  border-radius: 15px;
}

.profile-existing {
  padding: 13px;
  background: #f0efff;
  color: #5142c8;
  border-radius: 8px;
  margin-bottom: 25px;
  font-size: 14px;
}

.profile-field {
  display: flex;
  flex-direction: column;
  gap: 9px;
  margin-bottom: 22px;
}

.profile-field label {
  color: #35364c;
  font-weight: 700;
  font-size: 14px;
}

.profile-field input,
.profile-field textarea,
.profile-field select {
  width: 100%;
  padding: 14px;
  border: 1px solid #dedfea;
  border-radius: 8px;
  background: white;
  color: #25263c;
  font: inherit;
}

.profile-field textarea {
  resize: vertical;
}

.profile-submit {
  width: 100%;
  padding: 15px;
  border: 0;
  border-radius: 9px;
  background: #5b4bdb;
  color: white;
  font-weight: 700;
  cursor: pointer;
}

.profile-submit:disabled {
  opacity: 0.6;
  cursor: wait;
}

.profile-back {
  display: block;
  margin-top: 20px;
  text-align: center;
  color: #5142c8;
  font-weight: 700;
}

.profile-error,
.profile-success {
  padding: 12px;
  margin-bottom: 15px;
  border-radius: 8px;
  font-size: 14px;
}

.profile-error {
  color: #b91c1c;
  background: #fef2f2;
}

.profile-success {
  color: #15803d;
  background: #f0fdf4;
}

.profile-message {
  padding: 40px;
  text-align: center;
  background: white;
  border-radius: 12px;
  color: #777b8e;
}

@media (max-width: 600px) {
  .profile-navbar {
    padding: 15px;
    gap: 12px;
  }

  .profile-nav-links {
    gap: 10px;
    font-size: 12px;
  }

  .profile-form {
    padding: 20px;
  }

  .profile-heading h1 {
    font-size: 28px;
  }
}
</style>
