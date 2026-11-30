<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiFetch } from '../api'
import { validateProfileForm } from '../validation'
import AdminStatCard from '../components/admin/AdminStatCard.vue'
import UserSidebar from '../components/user/UserSidebar.vue'

const router = useRouter()
const activeSection = ref('overview')
const bookings = ref([])
const treks = ref([])
const profile = ref(null)
const profileForm = ref({ name: '', phone: '', password: '' })
const profileSaving = ref(false)
const loading = ref(true)
const refreshing = ref(false)
const submittingTrekId = ref(null)
const errorMessage = ref('')
const actionMessage = ref('')
const searchQuery = ref('')
const currentDate = new Intl.DateTimeFormat('en', {
  weekday: 'long',
  month: 'long',
  day: 'numeric',
}).format(new Date())

const pageTitle = computed(() => ({
  overview: 'Your adventure dashboard',
  treks: 'Explore treks',
  bookings: 'My bookings',
  profile: 'Profile settings',
}[activeSection.value]))
const pageDescription = computed(() => ({
  overview: 'Plan your next adventure and keep track of the trails you have booked.',
  treks: 'Find your next adventure and reserve your place on the trail.',
  bookings: 'Review your upcoming adventures and past trek bookings.',
  profile: 'Keep your contact information and password up to date.',
}[activeSection.value]))
const bookedCount = computed(() => bookings.value.filter((booking) => booking.status === 'Booked').length)
const completedCount = computed(() => bookings.value.filter((booking) => booking.status === 'Completed').length)
const upcomingBookings = computed(() =>
  bookings.value.filter((booking) => booking.status === 'Booked').slice(0, 4),
)
const bookedTrekIds = computed(() => new Set(
  bookings.value
    .filter((booking) => booking.status === 'Booked')
    .map((booking) => booking.trek_id),
))
const availableTreks = computed(() =>
  treks.value.filter((trek) => !bookedTrekIds.value.has(trek.id)),
)
const filteredTreks = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return availableTreks.value
  return availableTreks.value.filter((trek) =>
    ['name', 'location', 'difficulty', 'description'].some((field) =>
      String(trek[field] ?? '').toLowerCase().includes(query),
    ),
  )
})
const filteredBookings = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return bookings.value
  return bookings.value.filter((booking) =>
    [booking.status, booking.trek_details?.name, booking.trek_details?.location]
      .some((value) => String(value ?? '').toLowerCase().includes(query)),
  )
})

function clearUserSession() {
  sessionStorage.removeItem('access_token')
  sessionStorage.removeItem('refresh_token')
  sessionStorage.removeItem('user_role')
}

let refreshPromise

async function refreshAccessToken() {
  if (!refreshPromise) {
    refreshPromise = (async () => {
      const refreshToken = sessionStorage.getItem('refresh_token')
      if (!refreshToken) return false

      const response = await apiFetch('/api/refresh', {
        method: 'POST',
        headers: { Authorization: 'Bearer ' + refreshToken },
      })
      const isJson = response.headers.get('content-type')?.includes('application/json')
      const result = isJson ? await response.json() : {}
      if (!response.ok) {
        if (response.status === 401) {
          clearUserSession()
          await router.replace({ name: 'login' })
        }
        throw new Error(result.error || 'Could not refresh your session.')
      }
      if (!result.access_token || !result.refresh_token) {
        throw new Error('The server returned an invalid session.')
      }

      sessionStorage.setItem('access_token', result.access_token)
      sessionStorage.setItem('refresh_token', result.refresh_token)
      return true
    })().finally(() => {
      refreshPromise = null
    })
  }
  return refreshPromise
}

async function api(path, options = {}, retryAfterRefresh = true) {
  const token = sessionStorage.getItem('access_token')
  const response = await apiFetch(path, {
    ...options,
    headers: {
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
  })
  const isJson = response.headers.get('content-type')?.includes('application/json')
  const result = isJson ? await response.json() : {}
  if (!response.ok) {
    if (response.status === 401) {
      if (
        retryAfterRefresh
        && result.error === 'Authorization token has expired.'
        && await refreshAccessToken()
      ) {
        return api(path, options, false)
      }
      clearUserSession()
      await router.replace({ name: 'login' })
    }
    throw new Error(result.error || 'The request could not be completed.')
  }
  return result
}

async function loadDashboard(showSpinner = true) {
  if (showSpinner) loading.value = true
  else refreshing.value = true
  errorMessage.value = ''
  try {
    const [history, available, profileResult] = await Promise.all([
      api('/api/user/dashboard'),
      api('/api/user/treks'),
      api('/api/user/profile'),
    ])
    bookings.value = history.bookings ?? []
    treks.value = available.treks ?? []
    profile.value = profileResult.profile
    if (activeSection.value !== 'profile') {
      profileForm.value = {
        name: profile.value.name ?? '',
        phone: profile.value.phone ?? '',
        password: '',
      }
    }
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

function selectSection(section) {
  activeSection.value = section
  searchQuery.value = ''
  actionMessage.value = ''
}

async function updateProfile() {
  errorMessage.value = ''
  actionMessage.value = ''
  const validationError = validateProfileForm(profileForm.value)
  if (validationError) {
    errorMessage.value = validationError
    return
  }

  profileSaving.value = true
  try {
    const result = await api('/api/user/profile', {
      method: 'PUT',
      body: JSON.stringify({
        name: profileForm.value.name.trim(),
        phone: profileForm.value.phone.trim(),
        password: profileForm.value.password,
      }),
    })
    profile.value = {
      ...profile.value,
      name: profileForm.value.name.trim(),
      phone: profileForm.value.phone.trim() || null,
    }
    profileForm.value.password = ''
    actionMessage.value = result.message || 'Profile updated successfully.'
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    profileSaving.value = false
  }
}

async function bookTrek(trek) {
  if (submittingTrekId.value !== null) return
  if (!window.confirm(`Confirm your booking for ${trek.name}?`)) return
  submittingTrekId.value = trek.id
  errorMessage.value = ''
  actionMessage.value = ''
  try {
    await api('/api/user/bookings/create', {
      method: 'POST',
      body: JSON.stringify({ trek_id: trek.id }),
    })
    actionMessage.value = `Booking confirmed for ${trek.name}.`
    await loadDashboard(false)
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    submittingTrekId.value = null
  }
}

async function cancelBooking(booking) {
  const trekName = booking.trek_details?.name ?? 'this trek'
  if (!window.confirm(`Cancel your booking for ${trekName}?`)) return
  errorMessage.value = ''
  actionMessage.value = ''
  try {
    await api('/api/user/bookings/cancel', {
      method: 'PATCH',
      body: JSON.stringify({ booking_id: booking.id }),
    })
    actionMessage.value = `Booking for ${trekName} was cancelled.`
    await loadDashboard(false)
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function logout() {
  const accessToken = sessionStorage.getItem('access_token')
  const refreshToken = sessionStorage.getItem('refresh_token')
  if (refreshToken) {
    try {
      const response = await apiFetch('/api/user/logout', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${refreshToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ access_token: accessToken }),
      })
      const result = await response.json()
      if (!response.ok) throw new Error(result.error || 'Could not log out.')
    } catch (error) {
      errorMessage.value = `Could not revoke the current session: ${error.message}`
      return
    }
  }
  clearUserSession()
  await router.replace({ name: 'login' })
}

function formatDate(value) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('en', { month: 'short', day: 'numeric', year: 'numeric' }).format(
    new Date(`${value.slice(0, 10)}T00:00:00`),
  )
}

function statusClass(status) {
  return `status-${String(status ?? '').toLowerCase().replaceAll(' ', '-')}`
}

function initials(name) {
  return String(name ?? 'T').split(/\s+/).slice(0, 2).map((part) => part[0] ?? '').join('').toUpperCase()
}

function formatPrice(value) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(Number(value ?? 0))
}

onMounted(() => loadDashboard())
</script>

<template>
  <main class="admin-layout">
    <UserSidebar :active-section="activeSection" :profile="profile" @select="selectSection" @logout="logout" />

    <section class="admin-main">
      <header class="admin-topbar">
        <div class="breadcrumb"><span>Workspace</span><span class="breadcrumb-slash">/</span><strong>{{ pageTitle }}</strong></div>
        <div class="topbar-actions">
          <span class="current-date">{{ currentDate }}</span>
          <span class="topbar-avatar" aria-label="Trekker">{{ initials(profile?.name) }}</span>
        </div>
      </header>

      <div class="admin-content">
        <div class="page-heading">
          <div>
            <p class="admin-eyebrow">YOUR ADVENTURES / {{ activeSection.toUpperCase() }}</p>
            <h1>{{ pageTitle }}<span v-if="activeSection === 'overview'" class="heading-dot">.</span></h1>
            <p class="page-description">{{ pageDescription }}</p>
          </div>
          <button v-if="activeSection === 'overview'" class="admin-button primary-button" @click="selectSection('treks')">
            <span aria-hidden="true">＋</span> Find a trek
          </button>
        </div>

        <p v-if="errorMessage" class="dashboard-alert" role="alert">
          {{ errorMessage }}
          <button class="text-button" @click="loadDashboard()">Try again</button>
        </p>
        <p v-if="actionMessage" class="dashboard-success" role="status" aria-live="polite">{{ actionMessage }}</p>

        <template v-if="activeSection === 'overview'">
          <section class="stats-grid" aria-label="Your trekking overview">
            <AdminStatCard label="My bookings" :value="bookings.length" note="All your reservations" icon="▤" />
            <AdminStatCard label="Upcoming treks" :value="bookedCount" note="Trips waiting for you" icon="⌁" tone="blue" />
            <AdminStatCard label="Completed treks" :value="completedCount" note="Adventures you have finished" icon="↗" tone="orange" />
            <AdminStatCard label="Open adventures" :value="availableTreks.length" note="Discover your next trail" icon="♧" tone="purple" />
          </section>
          <section class="overview-grid">
            <article class="panel overview-panel">
              <div class="panel-heading">
                <div><h2>Upcoming adventures</h2><p>Your next booked experiences</p></div>
                <button class="text-button" @click="selectSection('bookings')">View bookings <span aria-hidden="true">→</span></button>
              </div>
              <div v-if="loading" class="empty-state">Loading your adventures…</div>
              <div v-else-if="upcomingBookings.length === 0" class="empty-state">No upcoming treks yet. Explore available adventures to get started.</div>
              <div v-else class="mini-list">
                <div v-for="booking in upcomingBookings" :key="booking.id" class="mini-list-row">
                  <span class="mini-trek-icon" aria-hidden="true">⌁</span>
                  <span class="mini-list-main"><strong>{{ booking.trek_details.name }}</strong><small>{{ booking.trek_details.location }} · {{ formatDate(booking.trek_details.start_date) }}</small></span>
                  <span class="status-pill" :class="statusClass(booking.status)">{{ booking.status }}</span>
                </div>
              </div>
            </article>
            <article class="panel quick-panel">
              <div class="panel-heading"><div><h2>Plan your next trip</h2><p>Your trail is waiting</p></div></div>
              <button class="quick-action" @click="selectSection('treks')"><span class="quick-icon green-icon">⌁</span><span><strong>Explore available treks</strong><small>{{ availableTreks.length }} adventures to discover</small></span><span class="quick-arrow">↗</span></button>
              <button class="quick-action" @click="selectSection('bookings')"><span class="quick-icon blue-icon">▤</span><span><strong>Review my bookings</strong><small>{{ bookedCount }} upcoming reservations</small></span><span class="quick-arrow">↗</span></button>
              <button class="quick-action" :disabled="refreshing" @click="loadDashboard(false)"><span class="quick-icon orange-icon">↻</span><span><strong>Refresh workspace</strong><small>Get the latest trek details</small></span><span class="quick-arrow">↗</span></button>
            </article>
          </section>
        </template>

        <section v-else-if="activeSection === 'profile'" class="panel profile-panel">
          <div class="panel-heading">
            <div><h2>Your profile</h2><p>Update your account details securely.</p></div>
          </div>
          <form class="operation-form profile-form" @submit.prevent="updateProfile">
            <div class="form-grid">
              <label>Name<input v-model.trim="profileForm.name" required maxlength="100" autocomplete="name" /></label>
              <label>Phone<input v-model.trim="profileForm.phone" type="tel" inputmode="numeric" maxlength="10" autocomplete="tel" required /></label>
              <label>Email<input :value="profile?.email || ''" type="email" readonly aria-describedby="profile-email-note" /></label>
              <label>Username<input :value="profile?.username || ''" readonly /></label>
              <label class="full-field">New password<input v-model="profileForm.password" type="password" minlength="8" maxlength="128" autocomplete="new-password" placeholder="Leave blank to keep your current password" /></label>
            </div>
            <p id="profile-email-note" class="modal-hint">Email and username cannot be changed here.</p>
            <div class="modal-actions"><button class="admin-button primary-button" :disabled="profileSaving">{{ profileSaving ? 'Saving…' : 'Save profile' }}</button></div>
          </form>
        </section>
        <section v-else class="panel data-panel">
          <div class="panel-heading data-heading">
            <div>
              <h2>{{ activeSection === 'treks' ? 'Available adventures' : 'Your booking history' }}</h2>
              <p>{{ activeSection === 'treks' ? `${filteredTreks.length} treks ready to explore` : `${bookings.length} bookings in your history` }}</p>
            </div>
            <div class="table-tools">
              <label class="search-box"><span aria-hidden="true">⌕</span><input v-model="searchQuery" type="search" :placeholder="activeSection === 'treks' ? 'Search treks...' : 'Search bookings...'" /></label>
              <button class="icon-button" aria-label="Refresh data" :disabled="refreshing" @click="loadDashboard(false)">↻</button>
            </div>
          </div>
          <div v-if="loading" class="empty-state">Loading your workspace…</div>
          <div v-else-if="activeSection === 'treks'" class="trek-card-grid">
            <article v-for="trek in filteredTreks" :key="trek.id" class="panel trek-card">
              <div class="trek-card-top">
                <span class="quick-icon green-icon" aria-hidden="true">⌁</span>
                <span class="status-pill" :class="statusClass(trek.status)">{{ trek.status }}</span>
              </div>
              <p class="admin-eyebrow">{{ trek.location }}</p>
              <h3>{{ trek.name }}</h3>
              <p class="trek-description">{{ trek.description || 'Discover a new trail and make your next adventure memorable.' }}</p>
              <div class="trek-details">
                <span>{{ trek.difficulty }}</span>
                <span>{{ trek.duration_days }} {{ trek.duration_days === 1 ? 'day' : 'days' }}</span>
                <span>{{ trek.available_slots }} {{ trek.available_slots === 1 ? 'spot' : 'spots' }} left</span>
              </div>
              <div class="trek-card-bottom">
                <span class="trek-price">{{ formatPrice(trek.price) }}<small> per person</small></span>
                <button class="admin-button primary-button" :disabled="trek.available_slots <= 0 || submittingTrekId !== null" @click="bookTrek(trek)">
                  {{ submittingTrekId === trek.id ? 'Booking…' : 'Book trek' }}
                </button>
              </div>
            </article>
            <div v-if="filteredTreks.length === 0" class="empty-state trek-empty">
              {{ treks.length === 0 ? 'There are no open treks right now. Check back soon.' : 'No available treks match your search.' }}
            </div>
          </div>
          <div v-else class="table-scroll">
            <table class="admin-table">
              <thead><tr><th>TREK</th><th>DESTINATION</th><th>DATES</th><th>BOOKED ON</th><th>STATUS</th><th><span class="sr-only">Actions</span></th></tr></thead>
              <tbody>
                <tr v-for="booking in filteredBookings" :key="booking.id">
                  <td><strong>{{ booking.trek_details.name }}</strong><small class="cell-subtitle">{{ booking.trek_details.difficulty }} · {{ booking.trek_details.duration_days }} days</small></td>
                  <td>{{ booking.trek_details.location }}</td>
                  <td>{{ formatDate(booking.trek_details.start_date) }}<small class="cell-subtitle">{{ formatDate(booking.trek_details.end_date) }}</small></td>
                  <td>{{ formatDate(booking.booking_date) }}</td>
                  <td><span class="status-pill" :class="statusClass(booking.status)">{{ booking.status }}</span></td>
                  <td><button v-if="booking.status === 'Booked'" class="row-action danger-action" @click="cancelBooking(booking)">Cancel booking</button></td>
                </tr>
                <tr v-if="filteredBookings.length === 0"><td colspan="6" class="empty-state">No bookings match your search.</td></tr>
              </tbody>
            </table>
          </div>
        </section>

        <footer class="admin-footer"><span>Trailhead · Your next adventure starts here</span><span>Go explore</span></footer>
      </div>
    </section>
  </main>
</template>
