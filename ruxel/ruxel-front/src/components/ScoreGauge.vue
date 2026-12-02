<script setup>
import { computed } from 'vue'
const props = defineProps({ value: { type: Number, default: 0 }, size: { type: Number, default: 160 }, label: String })
const r = 52, c = 2 * Math.PI * r
const off = computed(() => c * (1 - props.value / 100))
</script>
<template>
  <div class="relative inline-flex items-center justify-center" :style="{ width: size + 'px', height: size + 'px' }">
    <svg viewBox="0 0 120 120" class="-rotate-90 h-full w-full">
      <circle cx="60" cy="60" :r="r" fill="none" stroke="#2C2C2C" stroke-width="8" />
      <circle cx="60" cy="60" :r="r" fill="none" stroke="#D93A2E" stroke-width="8" :stroke-dasharray="c" :stroke-dashoffset="off" style="transition:stroke-dashoffset .6s" />
    </svg>
    <div class="absolute text-center"><div class="text-4xl font-bold">{{ value }}</div><div class="text-[10px] uppercase tracking-widest text-mu">{{ label }}</div></div>
  </div>
</template>
