<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AdminModal from '../components/admin/AdminModal.vue'
import AdminStatCard from '../components/admin/AdminStatCard.vue'
import StaffSidebar from '../components/admin/StaffSidebar.vue'
import { apiFetch } from '../api'

const router = useRouter()
const activeSection = ref('overview')
const treks = ref([])
const participants = ref([])
const selectedTrek = ref(null)
const targetTrek = ref(null)
const loading = ref(true)
const refreshing = ref(false)
const participantsLoading = ref(false)
const errorMessage = ref('')
const actionMessage = ref('')
const searchQuery = ref('')
const modal = ref(null)
const submitting = ref(false)
const completingBookingId = ref(null)
const modalError = ref('')
const slotValue = ref(0)
const statusValue = ref('')
const currentDate = new Intl.DateTimeFormat('en', {
  weekday: 'long',
  month: 'long',
  day: 'numeric',
}).format(new Date())

const pageTitle = computed(() => {
  if (selectedTrek.value) return 'Trek participants'
  return activeSection.value === 'overview' ? 'Good morning, Guide' : 'Assigned treks'
})
const pageDescription = computed(() => {
  if (selectedTrek.value) return `Manage participants for ${selectedTrek.value.name}.`
  return activeSection.value === 'overview'
    ? 'Here’s what’s happening across your assigned treks today.'
    : 'Review your trek schedule, participants, and trip operations.'
})
const totalParticipants = computed(() =>
  treks.value.reduce((total, trek) => total + Number(trek.registered_trekkers_count ?? 0), 0),
)
const totalSlots = computed(() =>
  treks.value.reduce((total, trek) => total + Number(trek.available_slots ?? 0), 0),
)
const activeTreks = computed(() =>
  treks.value.filter((trek) => trek.status !== 'Completed').length,
)
const filteredTreks = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return treks.value
  return treks.value.filter((trek) =>
    ['name', 'location', 'difficulty', 'status'].some((field) =>
      String(trek[field] ?? '').toLowerCase().includes(query),
    ),
  )
})
const filteredParticipants = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return participants.value
  return participants.value.filter((participant) =>
    ['name', 'username', 'email', 'phone', 'booking_status'].some((field) =>
      String(participant[field] ?? '').toLowerCase().includes(query),
    ),
  )
})

function clearStaffSession() {
  sessionStorage.removeItem('access_token')
  sessionStorage.removeItem('refresh_token')
  sessionStorage.removeItem('user_role')
}

async function api(path, options = {}) {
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
      clearStaffSession()
      await router.replace({ name: 'staff-login' })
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
    const result = await api('/api/staff/dashboard')
    treks.value = result.assigned_treks ?? []
    if (selectedTrek.value) {
      selectedTrek.value = treks.value.find((trek) => trek.id === selectedTrek.value.id) ?? null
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
  selectedTrek.value = null
  participants.value = []
  searchQuery.value = ''
  actionMessage.value = ''
}

async function showParticipants(trek) {
  selectedTrek.value = trek
  participants.value = []
  searchQuery.value = ''
  errorMessage.value = ''
  participantsLoading.value = true
  try {
    const result = await api('/api/staff/participants', {
      method: 'POST',
      body: JSON.stringify({ trek_id: trek.id }),
    })
    participants.value = result.participants ?? []
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    participantsLoading.value = false
  }
}

function openModal(type, trek) {
  modalError.value = ''
  actionMessage.value = ''
  targetTrek.value = trek
  if (type === 'slots') slotValue.value = trek.available_slots
  if (type === 'status') statusValue.value = trek.status
  modal.value = type
}

function closeModal() {
  if (!submitting.value) modal.value = null
}

async function submitOperation(path, method, payload, success) {
  submitting.value = true
  modalError.value = ''
  actionMessage.value = ''
  try {
    const result = await api(path, { method, body: JSON.stringify(payload) })
    actionMessage.value = result.message || success
    modal.value = null
    await loadDashboard(false)
  } catch (error) {
    modalError.value = error.message
  } finally {
    submitting.value = false
  }
}

function updateSlots() {
  if (!targetTrek.value) return
  submitOperation(
    '/api/staff/slots',
    'PATCH',
    { trek_id: targetTrek.value.id, available_slots: slotValue.value },
    'Available slots updated.',
  )
}

function updateStatus() {
  if (!targetTrek.value) return
  submitOperation(
    '/api/staff/status',
    'PATCH',
    { trek_id: targetTrek.value.id, status: statusValue.value },
    'Trek status updated.',
  )
}

function completeTrek() {
  if (!targetTrek.value) return
  submitOperation(
    '/api/staff/treks/complete_trek',
    'PATCH',
    { trek_id: targetTrek.value.id },
    'Trek and active participants marked as completed.',
  )
}

async function completeParticipant(participant) {
  completingBookingId.value = participant.booking_id
  errorMessage.value = ''
  try {
    const result = await api('/api/staff/bookings/complete', {
      method: 'PATCH',
      body: JSON.stringify({ booking_id: participant.booking_id }),
    })
    actionMessage.value = result.message || 'Participant marked as completed.'
    await loadDashboard(false)
    const trek = treks.value.find((item) => item.id === selectedTrek.value?.id)
    if (trek) await showParticipants(trek)
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    completingBookingId.value = null
  }
}

async function logout() {
  const accessToken = sessionStorage.getItem('access_token')
  const refreshToken = sessionStorage.getItem('refresh_token')
  if (refreshToken) {
    try {
      const response = await apiFetch('/api/staff/logout', {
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
  clearStaffSession()
  await router.replace({ name: 'staff-login' })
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
  return String(name ?? '').split(/\s+/).slice(0, 2).map((part) => part[0] ?? '').join('').toUpperCase()
}

onMounted(() => loadDashboard())
</script>

<template>
  <main class="admin-layout">
    <StaffSidebar :active-section="activeSection" @select="selectSection" @logout="logout" />

    <section class="admin-main">
      <header class="admin-topbar">
        <div class="breadcrumb"><span>Workspace</span><span class="breadcrumb-slash">/</span><strong>{{ pageTitle }}</strong></div>
        <div class="topbar-actions">
          <span class="current-date">{{ currentDate }}</span>
          <span class="topbar-avatar" aria-label="Staff member">S</span>
        </div>
      </header>

      <div class="admin-content">
        <div class="page-heading">
          <div>
            <p class="admin-eyebrow">WORKSPACE / {{ selectedTrek ? 'PARTICIPANTS' : activeSection.toUpperCase() }}</p>
            <h1>{{ pageTitle }}<span v-if="activeSection === 'overview' && !selectedTrek" class="heading-dot">.</span></h1>
            <p class="page-description">{{ pageDescription }}</p>
          </div>
          <button
            v-if="selectedTrek"
            class="admin-button secondary-button"
            @click="selectedTrek = null; participants = []; searchQuery = ''; actionMessage = ''"
          >
            ← Back to treks
          </button>
        </div>

        <p v-if="errorMessage" class="dashboard-alert" role="alert">
          {{ errorMessage }}
          <button class="text-button" @click="selectedTrek ? showParticipants(selectedTrek) : loadDashboard()">Try again</button>
        </p>
        <p v-if="actionMessage" class="dashboard-success" role="status">{{ actionMessage }}</p>

        <template v-if="activeSection === 'overview' && !selectedTrek">
          <section class="stats-grid" aria-label="Staff trekking overview">
            <AdminStatCard label="Assigned treks" :value="treks.length" note="Your scheduled adventures" icon="⌁" />
            <AdminStatCard label="Registered trekkers" :value="totalParticipants" note="Across your assigned treks" icon="♙" tone="blue" />
            <AdminStatCard label="Available slots" :value="totalSlots" note="Remaining places on your treks" icon="▤" tone="orange" />
            <AdminStatCard label="Active treks" :value="activeTreks" note="Not yet marked completed" icon="↗" tone="purple" />
          </section>
          <section class="overview-grid">
            <article class="panel overview-panel">
              <div class="panel-heading">
                <div><h2>Your assigned treks</h2><p>Upcoming adventures under your care</p></div>
                <button class="text-button" @click="selectSection('treks')">View all <span aria-hidden="true">→</span></button>
              </div>
              <div v-if="loading" class="empty-state">Loading your trek overview…</div>
              <div v-else-if="treks.length === 0" class="empty-state">No treks have been assigned to you yet.</div>
              <div v-else class="mini-list">
                <div v-for="trek in treks.slice(0, 4)" :key="trek.id" class="mini-list-row">
                  <span class="mini-trek-icon" aria-hidden="true">⌁</span>
                  <span class="mini-list-main"><strong>{{ trek.name }}</strong><small>{{ trek.location }} · {{ formatDate(trek.start_date) }}</small></span>
                  <span class="status-pill" :class="statusClass(trek.status)">{{ trek.status }}</span>
                </div>
              </div>
            </article>
            <article class="panel quick-panel">
              <div class="panel-heading"><div><h2>Quick actions</h2><p>Stay on top of your trips</p></div></div>
              <button class="quick-action" @click="selectSection('treks')"><span class="quick-icon green-icon">⌁</span><span><strong>View assigned treks</strong><small>{{ treks.length }} treks in your schedule</small></span><span class="quick-arrow">↗</span></button>
              <button v-if="treks[0]" class="quick-action" @click="showParticipants(treks[0])"><span class="quick-icon blue-icon">♙</span><span><strong>View participants</strong><small>Open {{ treks[0].name }}</small></span><span class="quick-arrow">↗</span></button>
              <button class="quick-action" :disabled="refreshing" @click="loadDashboard(false)"><span class="quick-icon orange-icon">↻</span><span><strong>Refresh workspace</strong><small>Get the latest trek details</small></span><span class="quick-arrow">↗</span></button>
            </article>
          </section>
        </template>

        <section v-else class="panel data-panel">
          <div class="panel-heading data-heading">
            <div>
              <h2>{{ selectedTrek ? selectedTrek.name : 'Assigned treks' }}</h2>
              <p>{{ selectedTrek ? `${filteredParticipants.length} participants` : `${treks.length} treks in your schedule` }}</p>
            </div>
            <div class="table-tools">
              <label class="search-box"><span aria-hidden="true">⌕</span><input v-model="searchQuery" type="search" :placeholder="selectedTrek ? 'Search participants...' : 'Search treks...'" /></label>
              <button class="icon-button" aria-label="Refresh data" :disabled="refreshing || participantsLoading" @click="selectedTrek ? showParticipants(selectedTrek) : loadDashboard(false)">↻</button>
            </div>
          </div>
          <div v-if="loading || participantsLoading" class="empty-state">Loading workspace data…</div>
          <div v-else-if="selectedTrek" class="table-scroll">
            <table class="admin-table">
              <thead><tr><th>TREKKER</th><th>EMAIL</th><th>PHONE</th><th>BOOKED ON</th><th>STATUS</th><th><span class="sr-only">Actions</span></th></tr></thead>
              <tbody>
                <tr v-for="participant in filteredParticipants" :key="participant.id">
                  <td><div class="person-cell"><span class="person-avatar">{{ initials(participant.name) }}</span><span><strong>{{ participant.name }}</strong><small class="cell-subtitle">@{{ participant.username }}</small></span></div></td>
                  <td>{{ participant.email }}</td><td>{{ participant.phone || '—' }}</td>
                  <td>{{ formatDate(participant.booking_date) }}</td>
                  <td><span class="status-pill" :class="statusClass(participant.booking_status)">{{ participant.booking_status }}</span></td>
                  <td><button class="row-action" :disabled="participant.booking_status !== 'Booked' || selectedTrek.status === 'Completed' || completingBookingId === participant.booking_id" @click="completeParticipant(participant)">{{ completingBookingId === participant.booking_id ? 'Saving…' : 'Mark complete' }}</button></td>
                </tr>
                <tr v-if="filteredParticipants.length === 0"><td colspan="6" class="empty-state">No participants match this search.</td></tr>
              </tbody>
            </table>
          </div>
          <div v-else-if="!selectedTrek" class="table-scroll">
            <table class="admin-table">
              <thead><tr><th>TREK</th><th>DESTINATION</th><th>DATES</th><th>PARTICIPANTS</th><th>SLOTS LEFT</th><th>STATUS</th><th><span class="sr-only">Actions</span></th></tr></thead>
              <tbody>
                <tr v-for="trek in filteredTreks" :key="trek.id">
                  <td><strong>{{ trek.name }}</strong><small class="cell-subtitle">#TRK-{{ String(trek.id).padStart(3, '0') }}</small></td>
                  <td>{{ trek.location }}</td>
                  <td>{{ formatDate(trek.start_date) }}<small class="cell-subtitle">{{ trek.duration_days }} days</small></td>
                  <td>{{ trek.registered_trekkers_count }}</td><td>{{ trek.available_slots }} / {{ trek.total_slots }}</td>
                  <td><span class="status-pill" :class="statusClass(trek.status)">{{ trek.status }}</span></td>
                  <td><div class="row-actions">
                    <button class="row-action" @click="showParticipants(trek)">Participants</button>
                    <button class="row-action" :disabled="trek.status === 'Completed'" @click="openModal('slots', trek)">Slots</button>
                    <button class="row-action" :disabled="trek.status === 'Completed'" @click="openModal('status', trek)">Status</button>
                    <button class="row-action danger-action" :disabled="trek.status === 'Completed'" @click="openModal('complete', trek)">Complete</button>
                  </div></td>
                </tr>
                <tr v-if="filteredTreks.length === 0"><td colspan="7" class="empty-state">No assigned treks match this search.</td></tr>
              </tbody>
            </table>
          </div>
        </section>

        <footer class="admin-footer"><span>Trailhead Staff</span><span>Make every journey count.</span></footer>
      </div>
    </section>

    <AdminModal v-if="modal" @close="closeModal">
      <template v-if="modal === 'slots'">
        <div class="modal-heading"><div><p class="admin-eyebrow">TREK OPERATIONS</p><h2>Update available slots</h2><p>Set the remaining capacity for {{ selectedTrek?.name }}.</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="updateSlots">
          <label>Available slots<input v-model.number="slotValue" type="number" min="0" :max="selectedTrek?.total_slots" required /></label>
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button primary-button" :disabled="submitting">{{ submitting ? 'Saving…' : 'Save slots' }}</button></div>
        </form>
      </template>
      <template v-else-if="modal === 'status'">
        <div class="modal-heading"><div><p class="admin-eyebrow">TREK OPERATIONS</p><h2>Update trek status</h2><p>Change the current status for {{ selectedTrek?.name }}.</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="updateStatus">
          <label>Status<select v-model="statusValue" required><option>Pending</option><option>Approved</option><option>Open</option><option>Closed</option></select></label>
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button primary-button" :disabled="submitting">{{ submitting ? 'Saving…' : 'Update status' }}</button></div>
        </form>
      </template>
      <template v-else>
        <div class="modal-heading"><div><p class="admin-eyebrow">TREK OPERATIONS</p><h2>Complete this trek?</h2><p>This marks {{ selectedTrek?.name }} and all active participants as completed. This action cannot be undone.</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="completeTrek">
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button danger-button" :disabled="submitting">{{ submitting ? 'Completing…' : 'Complete trek' }}</button></div>
        </form>
      </template>
    </AdminModal>
  </main>
</template>
