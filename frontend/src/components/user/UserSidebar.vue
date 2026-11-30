<script setup>
const props = defineProps({
  activeSection: { type: String, required: true },
  profile: { type: Object, default: null },
})

const emit = defineEmits(['select', 'logout'])

const sections = [
  { id: 'overview', label: 'Overview', icon: '◫' },
  { id: 'treks', label: 'Explore treks', icon: '⌁' },
  { id: 'bookings', label: 'My bookings', icon: '▤' },
  { id: 'profile', label: 'Profile', icon: '♙' },
]

function initials(name) {
  return String(name ?? 'T')
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0] ?? '')
    .join('')
    .toUpperCase()
}
</script>

<template>
  <aside class="admin-sidebar">
    <RouterLink class="admin-brand" to="/">
      <span class="brand-mark">T</span>
      <span>Trailhead<span class="brand-subtitle">TREKKER WORKSPACE</span></span>
    </RouterLink>

    <p class="sidebar-label">YOUR ADVENTURES</p>
    <nav aria-label="Trekker workspace">
      <button
        v-for="section in sections"
        :key="section.id"
        class="sidebar-link"
        :class="{ 'is-active': activeSection === section.id }"
        :aria-current="activeSection === section.id ? 'page' : undefined"
        @click="emit('select', section.id)"
      >
        <span class="sidebar-icon" aria-hidden="true">{{ section.icon }}</span>
        {{ section.label }}
      </button>
    </nav>

    <div class="sidebar-bottom">
      <div class="admin-profile">
        <span class="profile-avatar">{{ initials(props.profile?.name) }}</span>
        <span><strong>{{ props.profile?.name || 'Trekker' }}</strong><small>{{ props.profile?.email || 'Trailhead member' }}</small></span>
      </div>
      <button class="sidebar-link logout-link" @click="emit('logout')">
        <span class="sidebar-icon" aria-hidden="true">↪</span>
        Log out
      </button>
    </div>
  </aside>
</template>
