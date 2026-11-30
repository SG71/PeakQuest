<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AdminModal from '../components/admin/AdminModal.vue'
import AdminSidebar from '../components/admin/AdminSidebar.vue'
import AdminStatCard from '../components/admin/AdminStatCard.vue'
import AnalyticsCharts from '../components/admin/AnalyticsCharts.vue'
import { apiFetch } from '../api'
import { validateStaffForm, validateTrekForm } from '../validation'

const router = useRouter()
const activeSection = ref('overview')
const summary = ref({})
const analytics = ref({ booking_trends: [], popular_treks: [] })
const treks = ref([])
const bookings = ref([])
const users = ref([])
const staff = ref([])
const loading = ref(true)
const refreshing = ref(false)
const analyticsLoading = ref(false)
const analyticsError = ref('')
const previousMonth = new Date()
previousMonth.setMonth(previousMonth.getMonth() - 1)
const reportYear = ref(previousMonth.getFullYear())
const reportMonth = ref(previousMonth.getMonth() + 1)
const reportDownloading = ref(false)
const errorMessage = ref('')
const actionMessage = ref('')
const searchQuery = ref('')
const modal = ref(null)
const submitting = ref(false)
const modalError = ref('')

const trekForm = ref(emptyTrek())
const staffForm = ref({ name: '', username: '', email: '', phone: '', password: '', exp: 0 })
const assignment = ref({ trek_id: '', staff_id: '' })
const selectedUser = ref(null)
const selectedTrekId = ref(null)
const selectedTrek = ref(null)
const selectedStaffId = ref(null)
const moderationStatus = ref('')

function emptyTrek() {
  return {
    name: '',
    location: '',
    description: '',
    difficulty: 'Easy',
    duration_days: 1,
    total_slots: 10,
    available_slots: 10,
    start_date: '',
    end_date: '',
    status: 'Pending',
    price: 0,
  }
}

const sectionTitles = {
  overview: ['Good morning, Admin', 'Here’s what’s happening across your trekking operations today.'],
  treks: ['Trek management', 'Create, review, and organize your upcoming adventures.'],
  bookings: ['Bookings', 'Keep track of trek reservations and their current status.'],
  users: ['Trekkers', 'Manage participant accounts and account access.'],
  staff: ['Staff', 'Manage your guides and their experience details.'],
  analytics: ['Analytics', 'Track booking demand and trek participation.'],
}
const pageTitle = computed(() => sectionTitles[activeSection.value][0])
const pageDescription = computed(() => sectionTitles[activeSection.value][1])
const currentDate = new Intl.DateTimeFormat('en', { weekday: 'long', month: 'long', day: 'numeric' }).format(new Date())
const monthOptions = Array.from({ length: 12 }, (_, index) => ({
  value: index + 1,
  label: new Intl.DateTimeFormat('en', { month: 'long' }).format(new Date(2024, index, 1)),
}))

const filteredTreks = computed(() => filterRows(treks.value, ['name', 'location', 'difficulty', 'status']))
const filteredBookings = computed(() =>
  filterRows(bookings.value, ['id', 'trek_id', 'user_id', 'status']),
)
const filteredUsers = computed(() => filterRows(users.value, ['name', 'username', 'email', 'status']))
const filteredStaff = computed(() =>
  filterRows(staff.value, ['name', 'email', 'experience_years', 'status']),
)
const sectionCount = computed(() => ({
  treks: treks.value.length,
  bookings: bookings.value.length,
  users: users.value.length,
  staff: staff.value.length,
}[activeSection.value] ?? 0))

function filterRows(rows, fields) {
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return rows
  return rows.filter((row) => fields.some((field) => String(row[field] ?? '').toLowerCase().includes(query)))
}

function clearAdminSession() {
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
      clearAdminSession()
      await router.replace({ name: 'admin-login' })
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
    const [stats, trekData, bookingData, userData, staffData] = await Promise.all([
      api('/api/admin/dashboard'),
      api('/api/admin/treks/list'),
      api('/api/admin/bookings/list'),
      api('/api/admin/users/list'),
      api('/api/admin/staff/list'),
    ])
    summary.value = stats
    treks.value = trekData.list ?? []
    bookings.value = bookingData.list ?? []
    users.value = userData.list ?? []
    staff.value = staffData.list ?? []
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
  if (section === 'analytics') loadAnalytics()
}

function openModal(type, data = null) {
  modalError.value = ''
  if (type === 'trek' || type === 'edit-trek') {
    selectedTrekId.value = type === 'edit-trek' ? data.id : null
    trekForm.value = data ? { ...data } : emptyTrek()
  }
  if (type === 'staff' || type === 'edit-staff') {
    selectedStaffId.value = type === 'edit-staff' ? data.id : null
    staffForm.value = data
      ? {
          name: data.name,
          username: data.username ?? '',
          email: data.email,
          phone: data.phone ?? '',
          password: '',
          exp: data.experience_years,
        }
      : { name: '', username: '', email: '', phone: '', password: '', exp: 0 }
  }
  if (type === 'delete' && data) selectedTrek.value = data
  if (type === 'assign' && data) assignment.value = { trek_id: data.id, staff_id: data.assigned_staff_id ?? '' }
  if (type === 'moderate' && data) {
    selectedUser.value = data
    moderationStatus.value = data.status
  }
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

async function loadAnalytics() {
  analyticsLoading.value = true
  analyticsError.value = ''
  try {
    analytics.value = await api('/api/admin/reports')
  } catch (error) {
    analyticsError.value = error.message
  } finally {
    analyticsLoading.value = false
  }
}

async function downloadMonthlyReport() {
  reportDownloading.value = true
  analyticsError.value = ''
  try {
    const token = sessionStorage.getItem('access_token')
    const response = await apiFetch('/api/admin/reports/monthly', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ year: reportYear.value, month: reportMonth.value }),
    })
    if (!response.ok) {
      const result = await response.json()
      throw new Error(result.error || 'Could not download the monthly report.')
    }

    const url = URL.createObjectURL(await response.blob())
    const link = document.createElement('a')
    link.href = url
    link.download = `trek_report_${reportYear.value}_${String(reportMonth.value).padStart(2, '0')}.pdf`
    document.body.append(link)
    link.click()
    link.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
  } catch (error) {
    analyticsError.value = error.message
  } finally {
    reportDownloading.value = false
  }
}

function submitTrek() {
  const validationError = validateTrekForm(trekForm.value)
  if (validationError) {
    modalError.value = validationError
    return
  }
  const isEditing = selectedTrekId.value !== null
  submitOperation(
    isEditing ? '/api/admin/treks/update' : '/api/admin/treks/create',
    isEditing ? 'PUT' : 'POST',
    isEditing ? { ...trekForm.value, trek_id: selectedTrekId.value } : trekForm.value,
    isEditing ? 'Trek updated.' : 'Trek created.',
  )
}

function submitStaff() {
  const isEditing = selectedStaffId.value !== null
  const validationError = validateStaffForm(staffForm.value, isEditing)
  if (validationError) {
    modalError.value = validationError
    return
  }
  submitOperation(
    isEditing ? '/api/admin/staff/update' : '/api/admin/staff/create',
    isEditing ? 'PUT' : 'POST',
    isEditing
      ? {
          staff_id: selectedStaffId.value,
          name: staffForm.value.name,
          email: staffForm.value.email,
          phone: staffForm.value.phone,
          password: staffForm.value.password,
          exp: staffForm.value.exp,
        }
      : staffForm.value,
    isEditing ? 'Staff member updated.' : 'Staff member created.',
  )
}

function submitAssignment() {
  submitOperation('/api/admin/treks/assign', 'PUT', {
    trek_id: Number(assignment.value.trek_id),
    staff_id: assignment.value.staff_id ? Number(assignment.value.staff_id) : null,
  }, 'Guide assignment updated.')
}

function submitModeration() {
  submitOperation('/api/admin/accounts/moderate', 'PATCH', {
    user_id: selectedUser.value.id,
    status: moderationStatus.value,
  }, 'Account status updated.')
}

function deleteTrek(trek) {
  openModal('delete', trek)
}

function confirmDeleteTrek() {
  submitOperation(
    '/api/admin/treks/delete',
    'DELETE',
    { trek_id: selectedTrek.value.id },
    'Trek deleted.',
  )
}

async function logout() {
  const accessToken = sessionStorage.getItem('access_token')
  const refreshToken = sessionStorage.getItem('refresh_token')
  if (refreshToken) {
    try {
      await api('/api/admin/logout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${refreshToken}` },
        body: JSON.stringify({ access_token: accessToken }),
      })
    } catch (error) {
      errorMessage.value = `Could not revoke the current session: ${error.message}`
      return
    }
  }
  clearAdminSession()
  await router.replace({ name: 'admin-login' })
}

function formatDate(value) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('en', { month: 'short', day: 'numeric', year: 'numeric' }).format(
    new Date(`${value}T00:00:00`),
  )
}

function statusClass(status) {
  return `status-${String(status ?? '').toLowerCase().replaceAll(' ', '-')}`
}

function initials(name) {
  return String(name ?? '').split(/\s+/).slice(0, 2).map((part) => part[0] ?? '').join('').toUpperCase()
}

function trekName(id) {
  return treks.value.find((trek) => trek.id === id)?.name ?? `Trek #${id}`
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
    <AdminSidebar :active-section="activeSection" @select="selectSection" @logout="logout" />

    <section class="admin-main">
      <header class="admin-topbar">
        <div class="breadcrumb"><span>Workspace</span><span class="breadcrumb-slash">/</span><strong>{{ pageTitle }}</strong></div>
        <div class="topbar-actions">
          <span class="current-date">{{ currentDate }}</span>
          <span class="topbar-avatar" aria-label="Administrator">A</span>
        </div>
      </header>

      <div class="admin-content">
        <div class="page-heading">
          <div>
            <p class="admin-eyebrow">OVERVIEW / {{ activeSection.toUpperCase() }}</p>
            <h1>{{ pageTitle }}<span v-if="activeSection === 'overview'" class="heading-dot">.</span></h1>
            <p class="page-description">{{ pageDescription }}</p>
          </div>
          <button
            v-if="activeSection === 'overview' || activeSection === 'treks' || activeSection === 'staff'"
            class="admin-button primary-button"
            @click="openModal(activeSection === 'staff' ? 'staff' : 'trek')"
          >
            <span aria-hidden="true">＋</span>
            {{ activeSection === 'staff' ? 'Add staff member' : 'Create new trek' }}
          </button>
        </div>

        <p v-if="errorMessage" class="dashboard-alert" role="alert">
          {{ errorMessage }}
          <button class="text-button" @click="loadDashboard()">Try again</button>
        </p>
        <p v-if="actionMessage" class="dashboard-success" role="status">{{ actionMessage }}</p>

        <template v-if="activeSection === 'overview'">
          <section class="stats-grid" aria-label="Trekking overview">
            <AdminStatCard label="Total treks" :value="summary.total_treks ?? '—'" note="Across all destinations" icon="⌁" />
            <AdminStatCard label="Total bookings" :value="summary.total_bookings ?? '—'" note="All-time reservations" icon="▤" tone="blue" />
            <AdminStatCard label="Active bookings" :value="summary.active_bookings ?? '—'" note="Currently confirmed" icon="↗" tone="orange" />
            <AdminStatCard label="Total trekkers" :value="summary.total_users ?? '—'" note="Registered participants" icon="♙" tone="purple" />
          </section>
          <section class="overview-grid">
            <article class="panel overview-panel">
              <div class="panel-heading">
                <div><h2>Recent treks</h2><p>Your latest adventures</p></div>
                <button class="text-button" @click="selectSection('treks')">View all <span aria-hidden="true">→</span></button>
              </div>
              <div v-if="loading" class="empty-state">Loading your trek overview…</div>
              <div v-else-if="treks.length === 0" class="empty-state">No treks yet. Create your first adventure.</div>
              <div v-else class="mini-list">
                <div v-for="trek in treks.slice(0, 4)" :key="trek.id" class="mini-list-row">
                  <span class="mini-trek-icon" aria-hidden="true">⌁</span>
                  <span class="mini-list-main"><strong>{{ trek.name }}</strong><small>{{ trek.location }} · {{ formatDate(trek.start_date) }}</small></span>
                  <span class="status-pill" :class="statusClass(trek.status)">{{ trek.status }}</span>
                </div>
              </div>
            </article>
            <article class="panel quick-panel">
              <div class="panel-heading"><div><h2>Quick actions</h2><p>Manage your workspace</p></div></div>
              <button class="quick-action" @click="openModal('trek')"><span class="quick-icon green-icon">＋</span><span><strong>Create a trek</strong><small>Plan a new adventure</small></span><span class="quick-arrow">↗</span></button>
              <button class="quick-action" @click="selectSection('bookings')"><span class="quick-icon blue-icon">▤</span><span><strong>Review bookings</strong><small>{{ summary.active_bookings ?? 0 }} active reservations</small></span><span class="quick-arrow">↗</span></button>
              <button class="quick-action" @click="openModal('staff')"><span class="quick-icon orange-icon">♧</span><span><strong>Add a staff member</strong><small>Grow your guide team</small></span><span class="quick-arrow">↗</span></button>
            </article>
          </section>
        </template>

        <template v-else-if="activeSection === 'analytics'">
          <p v-if="analyticsError" class="dashboard-alert" role="alert">
            {{ analyticsError }}
            <button class="text-button" @click="loadAnalytics">Try again</button>
          </p>
          <div v-if="analyticsLoading" class="empty-state">Loading participation analytics…</div>
          <template v-else>
            <section class="stats-grid analytics-summary" aria-label="Analytics summary">
              <AdminStatCard
                label="All-time bookings"
                :value="summary.total_bookings ?? bookings.length"
                note="Recorded reservations"
                icon="▤"
                tone="blue"
              />
              <AdminStatCard
                label="Active bookings"
                :value="summary.active_bookings ?? '—'"
                note="Currently booked"
                icon="↗"
                tone="orange"
              />
              <AdminStatCard
                label="Popular trek"
                :value="analytics.popular_treks[0]?.name ?? '—'"
                note="Most non-cancelled participants"
                icon="⌁"
                tone="green"
              />
              <AdminStatCard
                label="Latest month participants"
                :value="analytics.booking_trends.at(-1)?.participants ?? 0"
                note="Distinct non-cancelled participants"
                icon="♙"
                tone="purple"
              />
            </section>
            <AnalyticsCharts
              :booking-trends="analytics.booking_trends"
              :popular-treks="analytics.popular_treks"
            />
            <section class="panel data-panel monthly-report">
              <div class="panel-heading report-heading">
                <div><h2>Monthly participation report</h2><p>Bookings and distinct participants for the last 12 months</p></div>
                <form class="report-controls" @submit.prevent="downloadMonthlyReport">
                  <label class="sr-only" for="report-month">Report month</label>
                  <select id="report-month" v-model.number="reportMonth">
                    <option v-for="month in monthOptions" :key="month.value" :value="month.value">{{ month.label }}</option>
                  </select>
                  <label class="sr-only" for="report-year">Report year</label>
                  <input id="report-year" v-model.number="reportYear" type="number" min="2000" max="2200" required />
                  <button class="admin-button" :disabled="reportDownloading">{{ reportDownloading ? 'Preparing…' : 'Download PDF' }}</button>
                </form>
              </div>
              <div class="table-scroll">
                <table class="admin-table">
                  <thead><tr><th>MONTH</th><th>BOOKINGS</th><th>PARTICIPANTS</th></tr></thead>
                  <tbody>
                    <tr v-for="month in analytics.booking_trends" :key="month.month">
                      <td>{{ month.label }}</td>
                      <td>{{ month.bookings }}</td>
                      <td>{{ month.participants }}</td>
                    </tr>
                    <tr v-if="analytics.booking_trends.length === 0">
                      <td colspan="3" class="empty-state">No monthly data is available yet.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>
          </template>
        </template>

        <template v-else>
          <section class="panel data-panel">
            <div class="panel-heading data-heading">
              <div><h2>{{ pageTitle }}</h2><p>{{ sectionCount }} records in your workspace</p></div>
              <div class="table-tools">
                <label class="search-box"><span aria-hidden="true">⌕</span><input v-model="searchQuery" type="search" :placeholder="`Search ${activeSection}...`" /></label>
                <button class="icon-button" aria-label="Refresh data" :disabled="refreshing" @click="loadDashboard(false)">↻</button>
              </div>
            </div>
            <div v-if="loading" class="empty-state">Loading workspace data…</div>
            <div v-else-if="activeSection === 'treks'" class="table-scroll">
              <table class="admin-table">
                <thead><tr><th>TREK</th><th>DESTINATION</th><th>DATES</th><th>DIFFICULTY</th><th>STATUS</th><th>PRICE</th><th><span class="sr-only">Actions</span></th></tr></thead>
                <tbody>
                  <tr v-for="trek in filteredTreks" :key="trek.id">
                    <td><strong>{{ trek.name }}</strong><small class="cell-subtitle">#TRK-{{ String(trek.id).padStart(3, '0') }}</small></td>
                    <td>{{ trek.location }}</td><td>{{ formatDate(trek.start_date) }}<small class="cell-subtitle">{{ trek.duration_days }} days</small></td>
                    <td>{{ trek.difficulty }}</td><td><span class="status-pill" :class="statusClass(trek.status)">{{ trek.status }}</span></td>
                    <td>{{ formatPrice(trek.price) }}</td>
                    <td><div class="row-actions"><button class="row-action" :disabled="trek.status === 'Completed'" :title="trek.status === 'Completed' ? 'Completed treks are read-only' : undefined" @click="openModal('edit-trek', trek)">Edit</button><button class="row-action" :disabled="trek.status === 'Completed'" :title="trek.status === 'Completed' ? 'Completed treks cannot be reassigned' : undefined" @click="openModal('assign', trek)">Assign guide</button><button class="row-action danger-action" @click="deleteTrek(trek)">Delete</button></div></td>
                  </tr>
                  <tr v-if="filteredTreks.length === 0"><td colspan="7" class="empty-state">No treks match this search.</td></tr>
                </tbody>
              </table>
            </div>
            <div v-else-if="activeSection === 'bookings'" class="table-scroll">
              <table class="admin-table">
                <thead><tr><th>BOOKING</th><th>TREK</th><th>TREKKER ID</th><th>BOOKED ON</th><th>STATUS</th></tr></thead>
                <tbody>
                  <tr v-for="booking in filteredBookings" :key="booking.id">
                    <td><strong>#BK-{{ String(booking.id).padStart(4, '0') }}</strong></td><td>{{ trekName(booking.trek_id) }}</td><td>#{{ booking.user_id }}</td>
                    <td>{{ formatDate(booking.booking_date?.slice(0, 10)) }}</td><td><span class="status-pill" :class="statusClass(booking.status)">{{ booking.status }}</span></td>
                  </tr>
                  <tr v-if="filteredBookings.length === 0"><td colspan="5" class="empty-state">No bookings match this search.</td></tr>
                </tbody>
              </table>
            </div>
            <div v-else-if="activeSection === 'users'" class="table-scroll">
              <table class="admin-table">
                <thead><tr><th>TREKKER</th><th>EMAIL</th><th>PHONE</th><th>STATUS</th><th><span class="sr-only">Actions</span></th></tr></thead>
                <tbody>
                  <tr v-for="user in filteredUsers" :key="user.id">
                    <td><div class="person-cell"><span class="person-avatar">{{ initials(user.name) }}</span><span><strong>{{ user.name }}</strong><small class="cell-subtitle">@{{ user.username }}</small></span></div></td>
                    <td>{{ user.email }}</td><td>{{ user.phone || '—' }}</td><td><span class="status-pill" :class="statusClass(user.status)">{{ user.status }}</span></td>
                    <td><button class="row-action" @click="openModal('moderate', user)">Manage access</button></td>
                  </tr>
                  <tr v-if="filteredUsers.length === 0"><td colspan="5" class="empty-state">No trekkers match this search.</td></tr>
                </tbody>
              </table>
            </div>
            <div v-else-if="activeSection === 'staff'" class="table-scroll">
              <table class="admin-table">
                <thead><tr><th>STAFF MEMBER</th><th>EMAIL</th><th>PHONE</th><th>EXPERIENCE</th><th>STATUS</th><th><span class="sr-only">Actions</span></th></tr></thead>
                <tbody>
                  <tr v-for="member in filteredStaff" :key="member.id">
                    <td><div class="person-cell"><span class="person-avatar staff-avatar">{{ initials(member.name) }}</span><span><strong>{{ member.name }}</strong><small class="cell-subtitle">Staff #{{ member.id }}</small></span></div></td>
                    <td>{{ member.email }}</td><td>{{ member.phone || '—' }}</td><td>{{ member.experience_years }} years</td>
                    <td><span class="status-pill" :class="statusClass(member.status)">{{ member.status }}</span></td>
                    <td><button class="row-action" @click="openModal('edit-staff', member)">Edit</button></td>
                  </tr>
                  <tr v-if="filteredStaff.length === 0"><td colspan="6" class="empty-state">No staff members match this search.</td></tr>
                </tbody>
              </table>
            </div>
          </section>
        </template>

        <footer class="admin-footer"><span>Trailhead Admin</span><span>Make every journey count.</span></footer>
      </div>
    </section>

    <AdminModal v-if="modal" @close="closeModal">
      <template v-if="modal === 'trek' || modal === 'edit-trek'">
        <div class="modal-heading"><div><p class="admin-eyebrow">TREK MANAGEMENT</p><h2>{{ modal === 'edit-trek' ? 'Edit trek' : 'Create a new trek' }}</h2><p>Fill in the details to {{ modal === 'edit-trek' ? 'update this adventure.' : 'add an adventure to your schedule.' }}</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="submitTrek">
          <div class="form-grid">
            <label class="full-field">Trek name<input v-model.trim="trekForm.name" required maxlength="120" placeholder="e.g. Alpine Lake Trail" /></label>
            <label>Destination<input v-model.trim="trekForm.location" required maxlength="120" placeholder="e.g. Himachal Pradesh" /></label>
            <label>Difficulty<select v-model="trekForm.difficulty"><option>Easy</option><option>Moderate</option><option>Hard</option></select></label>
            <label>Start date<input v-model="trekForm.start_date" type="date" required /></label>
            <label>End date<input v-model="trekForm.end_date" type="date" required /></label>
            <label>Duration (days)<input v-model.number="trekForm.duration_days" type="number" min="1" required /></label>
            <label>Price (INR)<input v-model.number="trekForm.price" type="number" min="0" step="1" required /></label>
            <label>Total slots<input v-model.number="trekForm.total_slots" type="number" min="1" required /></label>
            <label>Available slots<input v-model.number="trekForm.available_slots" type="number" min="0" :max="trekForm.total_slots" required /></label>
            <label>Status<select v-model="trekForm.status"><option>Pending</option><option>Approved</option><option>Open</option><option>Closed</option></select></label>
            <label class="full-field">Description<textarea v-model.trim="trekForm.description" rows="3" placeholder="Tell trekkers what to expect..." /></label>
          </div>
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button primary-button" :disabled="submitting">{{ submitting ? 'Saving…' : modal === 'edit-trek' ? 'Save changes' : 'Create trek' }}</button></div>
        </form>
      </template>

      <template v-else-if="modal === 'staff' || modal === 'edit-staff'">
        <div class="modal-heading"><div><p class="admin-eyebrow">TEAM MANAGEMENT</p><h2>{{ modal === 'edit-staff' ? 'Edit staff member' : 'Add a staff member' }}</h2><p>{{ modal === 'edit-staff' ? 'Update this guide’s contact or experience details.' : 'Create a guide account for your trekking team.' }}</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="submitStaff">
          <div class="form-grid">
            <label>Name<input v-model.trim="staffForm.name" required maxlength="100" /></label>
            <label v-if="!selectedStaffId">Username<input v-model.trim="staffForm.username" required maxlength="50" /></label>
            <label>Email<input v-model.trim="staffForm.email" type="email" required maxlength="120" /></label>
            <label>Phone<input v-model.trim="staffForm.phone" type="tel" maxlength="10" required /></label>
            <label>Password<input v-model="staffForm.password" type="password" :required="!selectedStaffId" minlength="8" autocomplete="new-password" :placeholder="selectedStaffId ? 'Leave blank to keep current password' : ''" /></label>
            <label>Experience (years)<input v-model.number="staffForm.exp" type="number" min="0" required /></label>
          </div>
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button primary-button" :disabled="submitting">{{ submitting ? 'Saving…' : modal === 'edit-staff' ? 'Save changes' : 'Add staff member' }}</button></div>
        </form>
      </template>

      <template v-else-if="modal === 'assign'">
        <div class="modal-heading"><div><p class="admin-eyebrow">TREK MANAGEMENT</p><h2>Assign a guide</h2><p>Choose who will lead <strong>{{ treks.find((trek) => trek.id === assignment.trek_id)?.name }}</strong>.</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="submitAssignment">
          <label>Guide<select v-model="assignment.staff_id"><option value="">Unassigned</option><option v-for="member in staff.filter((item) => item.status === 'active')" :key="member.id" :value="String(member.id)">{{ member.name }} · {{ member.experience_years }} years</option></select></label>
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button primary-button" :disabled="submitting">{{ submitting ? 'Saving…' : 'Save assignment' }}</button></div>
        </form>
      </template>

      <template v-else-if="modal === 'moderate'">
        <div class="modal-heading"><div><p class="admin-eyebrow">ACCOUNT MANAGEMENT</p><h2>Manage trekker access</h2><p>Update account access for <strong>{{ selectedUser?.name }}</strong>.</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <form class="operation-form" @submit.prevent="submitModeration">
          <label>Account status<select v-model="moderationStatus"><option value="active">Active</option><option value="blacklist">Blacklisted</option><option value="deactivate">Deactivated</option></select></label>
          <p class="modal-hint">Changes take effect immediately and may prevent the trekker from signing in.</p>
          <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
          <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Cancel</button><button class="admin-button primary-button" :disabled="submitting">{{ submitting ? 'Saving…' : 'Update account' }}</button></div>
        </form>
      </template>

      <template v-else-if="modal === 'delete'">
        <div class="modal-heading"><div><p class="admin-eyebrow">TREK MANAGEMENT</p><h2>Delete this trek?</h2><p>This will permanently remove <strong>{{ selectedTrek?.name }}</strong> and its associated bookings.</p></div><button class="modal-close" aria-label="Close dialog" @click="closeModal">×</button></div>
        <div class="modal-actions"><button type="button" class="admin-button secondary-button" @click="closeModal">Keep trek</button><button class="admin-button danger-button" :disabled="submitting" @click="confirmDeleteTrek">{{ submitting ? 'Deleting…' : 'Delete trek' }}</button></div>
        <p v-if="modalError" class="error" role="alert">{{ modalError }}</p>
      </template>
    </AdminModal>
  </main>
</template>
