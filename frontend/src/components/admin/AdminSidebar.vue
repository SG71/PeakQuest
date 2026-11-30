<script setup>
defineProps({
  activeSection: { type: String, required: true },
})

const emit = defineEmits(['select', 'logout'])

const sections = [
  { id: 'overview', label: 'Overview', icon: '◫' },
  { id: 'treks', label: 'Treks', icon: '⌁' },
  { id: 'bookings', label: 'Bookings', icon: '▤' },
  { id: 'users', label: 'Trekkers', icon: '♙' },
  { id: 'staff', label: 'Staff', icon: '♧' },
  { id: 'analytics', label: 'Analytics', icon: '▥' },
]
</script>

<template>
  <aside class="admin-sidebar">
    <RouterLink class="admin-brand" to="/">
      <span class="brand-mark">T</span>
      <span>Trailhead<span class="brand-subtitle">ADMIN CONSOLE</span></span>
    </RouterLink>

    <p class="sidebar-label">WORKSPACE</p>
    <nav aria-label="Admin workspace">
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
        <span v-if="section.id === 'treks'" class="nav-chevron">›</span>
      </button>
    </nav>

    <div class="sidebar-bottom">
      <div class="admin-profile">
        <span class="profile-avatar">A</span>
        <span><strong>Administrator</strong><small>Workspace owner</small></span>
      </div>
      <button class="sidebar-link logout-link" @click="emit('logout')">
        <span class="sidebar-icon" aria-hidden="true">↪</span>
        Log out
      </button>
    </div>
  </aside>
</template>
