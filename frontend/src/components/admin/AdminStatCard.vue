<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [Number, String], required: true },
  note: { type: String, required: true },
  icon: { type: String, required: true },
  tone: { type: String, default: 'green' },
})
</script>

<template>
  <article class="stat-card">
    <div class="stat-card-top">
      <span class="stat-label">{{ label }}</span>
      <span class="stat-icon" :class="`tone-${tone}`" aria-hidden="true">{{ icon }}</span>
    </div>
    <strong class="stat-value">{{ value }}</strong>
    <span class="stat-note">{{ note }}</span>
  </article>
</template>
