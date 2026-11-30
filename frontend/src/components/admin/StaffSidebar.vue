<script setup>
defineProps({
  activeSection: { type: String, required: true },
})

const emit = defineEmits(['select', 'logout'])

const sections = [
  { id: 'overview', label: 'Overview', icon: '◫' },
  { id: 'treks', label: 'Assigned treks', icon: '⌁' },
]
</script>

<template>
  <aside class="admin-sidebar">
    <RouterLink class="admin-brand" to="/">
      <span class="brand-mark">T</span>
      <span>Trailhead<span class="brand-subtitle">STAFF WORKSPACE</span></span>
    </RouterLink>

    <p class="sidebar-label">WORKSPACE</p>
    <nav aria-label="Staff workspace">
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
        <span class="profile-avatar">S</span>
        <span><strong>Staff member</strong><small>Trek guide</small></span>
      </div>
      <button class="sidebar-link logout-link" @click="emit('logout')">
        <span class="sidebar-icon" aria-hidden="true">↪</span>
        Log out
      </button>
    </div>
  </aside>
</template>
