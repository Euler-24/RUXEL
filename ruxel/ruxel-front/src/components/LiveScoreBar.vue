<script setup>
import VerdictBadge from './VerdictBadge.vue'
defineProps({ score: Number, verdict: String, benefice: Number, loading: Boolean })
</script>
<template>
  <div class="card space-y-3" :class="{ 'opacity-70': loading }">
    <div class="flex items-center justify-between"><span class="label !mb-0">Score en direct</span><VerdictBadge v-if="verdict" :verdict="verdict" /></div>
    <div class="flex items-end justify-between"><span class="text-5xl font-bold">{{ score ?? '–' }}<span class="text-lg text-mu">/100</span></span>
      <span v-if="benefice != null" class="text-right text-sm text-mu">Bénéfice estimé<br /><b class="text-tx">{{ benefice.toLocaleString('fr-FR') }} F</b></span></div>
    <div class="relative h-2 bg-ln"><div class="h-full bg-rd transition-all duration-300" :style="{ width: (score || 0) + '%' }" />
      <span class="absolute top-0 h-full w-px bg-tx" style="left:40%" /><span class="absolute top-0 h-full w-px bg-tx" style="left:65%" /></div>
    <div class="flex justify-between text-[10px] text-mu"><span>Stop &lt; 40</span><span>Pivot 40–64</span><span>Go ≥ 65</span></div>
  </div>
</template>
