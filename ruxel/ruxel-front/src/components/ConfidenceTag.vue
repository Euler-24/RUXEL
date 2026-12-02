<script setup>defineProps({ level: String })</script>
<template><span class="tag" :class="{ '!border-rd !text-rd': level === 'basse' }">Confiance {{ level }}</span></template>
