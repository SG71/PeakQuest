<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import Chart from 'chart.js/auto'

const props = defineProps({
  bookingTrends: { type: Array, required: true },
  popularTreks: { type: Array, required: true },
})

const trendsCanvas = ref(null)
const popularCanvas = ref(null)
let trendsChart
let popularChart

function renderCharts() {
  trendsChart?.destroy()
  popularChart?.destroy()
  if (!trendsCanvas.value || !popularCanvas.value) return

  trendsChart = new Chart(trendsCanvas.value, {
    type: 'line',
    data: {
      labels: props.bookingTrends.map((month) => month.label),
      datasets: [
        {
          label: 'Bookings',
          data: props.bookingTrends.map((month) => month.bookings),
          borderColor: '#315f42',
          backgroundColor: 'rgb(49 95 66 / 12%)',
          fill: true,
          tension: 0.3,
        },
        {
          label: 'Participants',
          data: props.bookingTrends.map((month) => month.participants),
          borderColor: '#3972a5',
          backgroundColor: 'rgb(57 114 165 / 10%)',
          tension: 0.3,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { intersect: false, mode: 'index' },
      plugins: { legend: { position: 'bottom' } },
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  })

  popularChart = new Chart(popularCanvas.value, {
    type: 'bar',
    data: {
      labels: props.popularTreks.map((trek) => trek.name),
      datasets: [{
        label: 'Participants',
        data: props.popularTreks.map((trek) => trek.participants),
        backgroundColor: '#658b69',
        borderRadius: 4,
      }],
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { x: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  })
}

watch(
  () => [props.bookingTrends, props.popularTreks],
  async () => {
    await nextTick()
    renderCharts()
  },
  { deep: true },
)

onMounted(renderCharts)
onBeforeUnmount(() => {
  trendsChart?.destroy()
  popularChart?.destroy()
})
</script>

<template>
  <section class="analytics-chart-grid" aria-label="Booking analytics charts">
    <article class="panel analytics-chart-panel">
      <div class="panel-heading">
        <div><h2>Booking trends</h2><p>Monthly bookings and distinct participants</p></div>
      </div>
      <div class="chart-container">
        <canvas ref="trendsCanvas" role="img" aria-label="Line chart of monthly bookings and participation" />
      </div>
    </article>
    <article class="panel analytics-chart-panel">
      <div class="panel-heading">
        <div><h2>Most popular treks</h2><p>Top five by distinct non-cancelled participants</p></div>
      </div>
      <div class="chart-container">
        <canvas ref="popularCanvas" role="img" aria-label="Bar chart of the most popular treks" />
      </div>
    </article>
  </section>
</template>
