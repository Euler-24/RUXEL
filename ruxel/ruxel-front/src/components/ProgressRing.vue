<script setup>
import ScoreGauge from './ScoreGauge.vue'
defineProps({ value: Number })
</script>
<template><ScoreGauge :value="value" :size="200" label="progression" /></template>
