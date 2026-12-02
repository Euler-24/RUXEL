<script setup>
import { computed } from 'vue'
const props = defineProps({ verdict: String })
const t = computed(() => ({ go: 'GO', pivot: 'PIVOT', stop: 'STOP' })[props.verdict])
</script>
<template><span class="inline-block px-4 py-1 text-sm font-bold tracking-[0.25em]" :class="verdict === 'go' ? 'bg-tx text-bk' : verdict === 'pivot' ? 'border-2 border-rd text-rd' : 'bg-rd text-tx'">{{ t }}</span></template>
