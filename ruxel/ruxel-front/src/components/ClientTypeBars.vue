<script setup>defineProps({ items: Array })</script>
<template><div class="space-y-3"><div v-for="c in items" :key="c.id"><div class="mb-1 flex justify-between text-sm"><span>{{ c.nom || c.id }}</span><b>{{ c.score }}</b></div>
  <div class="h-2 bg-ln"><div class="h-full bg-rd" :style="{ width: c.score + '%' }" /></div></div></div></template>
