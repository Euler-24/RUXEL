<script setup>
import { computed } from 'vue'
// items : [{ label, values: [n, n] }] ; series : [{ name, color }] ; barres horizontales groupées
const props = defineProps({ items: Array, series: Array, max: { type: Number, default: 100 }, unit: { type: String, default: '' } })
const rowH = computed(() => props.series.length * 15 + 14), H = computed(() => props.items.length * rowH.value + 6)
const W = 520, X0 = 150, BW = 300
const w = (v) => Math.max(0, Math.min(1, (v || 0) / props.max)) * BW
</script>
<template>
  <div>
    <div v-if="series.length > 1" class="mb-2 flex flex-wrap gap-4 text-xs text-mu"><span v-for="s in series" :key="s.name" class="flex items-center gap-1.5"><i class="inline-block h-2 w-2" :style="{ background: s.color }" />{{ s.name }}</span></div>
    <svg :viewBox="`0 0 ${W} ${H}`" class="w-full" role="img">
      <g v-for="(it, i) in items" :key="it.label" :transform="`translate(0 ${i * rowH + 4})`">
        <text x="0" :y="series.length * 7.5 + 4" class="fill-tx" font-size="11">{{ it.label.length > 22 ? it.label.slice(0, 21) + '…' : it.label }}</text>
        <g v-for="(s, k) in series" :key="s.name">
          <rect :x="X0" :y="k * 15" :width="BW" height="11" fill="#2C2C2C" />
          <rect :x="X0" :y="k * 15" :width="w(it.values[k])" height="11" :fill="s.color" />
          <text :x="X0 + BW + 8" :y="k * 15 + 9" class="fill-tx" font-size="10.5">{{ it.values[k] == null ? '—' : Math.round(it.values[k]) + unit }}</text>
        </g>
      </g>
    </svg>
  </div>
</template>
