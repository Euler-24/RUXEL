<script setup>
import SourceTag from './SourceTag.vue'
defineProps({ label: String, value: [String, Number], sub: String, source: String })
</script>
<template>
  <div class="card !p-4"><div class="mb-2 flex items-start justify-between gap-2"><span class="label !mb-0">{{ label }}</span><SourceTag :source="source" /></div>
    <div class="text-2xl font-bold leading-none">{{ value ?? '—' }}</div><div v-if="sub" class="mt-1.5 text-xs text-mu">{{ sub }}</div></div>
</template>
