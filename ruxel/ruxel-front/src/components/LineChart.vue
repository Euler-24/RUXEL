<script setup>
import { computed } from 'vue'
const props = defineProps({ labels: Array, series: Array })   // series : [{ name, color, values }]
const W = 520, H = 210, L = 38, R = 14, T = 12, B = 30
const step = computed(() => { const m = Math.max(1, ...props.series.flatMap((s) => s.values)) / 4, p = 10 ** Math.floor(Math.log10(m)); return [1, 2, 5, 10].find((f) => f * p >= m) * p })
const top = computed(() => step.value * 4)
const x = (i) => L + (props.labels.length < 2 ? (W - L - R) / 2 : (i / (props.labels.length - 1)) * (W - L - R))
const y = (v) => T + (1 - v / top.value) * (H - T - B)
const pts = (s) => s.values.map((v, i) => `${x(i)},${y(v)}`).join(' ')
</script>
<template>
  <div>
    <div class="mb-2 flex flex-wrap gap-4 text-xs text-mu"><span v-for="s in series" :key="s.name" class="flex items-center gap-1.5"><i class="inline-block h-0.5 w-4" :style="{ background: s.color }" />{{ s.name }}</span></div>
    <svg :viewBox="`0 0 ${W} ${H}`" class="w-full" role="img">
      <g v-for="k in 5" :key="k"><line :x1="L" :x2="W - R" :y1="y(step * (k - 1))" :y2="y(step * (k - 1))" stroke="#2C2C2C" /><text :x="L - 6" :y="y(step * (k - 1)) + 3" text-anchor="end" class="fill-mu" font-size="10">{{ step * (k - 1) }}</text></g>
      <text v-for="(l, i) in labels" :key="l" :x="x(i)" :y="H - 10" text-anchor="middle" class="fill-mu" font-size="10">{{ l }}</text>
      <g v-for="s in series" :key="s.name"><polyline :points="pts(s)" fill="none" :stroke="s.color" stroke-width="2.2" /><circle v-for="(v, i) in s.values" :key="i" :cx="x(i)" :cy="y(v)" r="3.5" :fill="s.color" /></g>
    </svg>
  </div>
</template>
