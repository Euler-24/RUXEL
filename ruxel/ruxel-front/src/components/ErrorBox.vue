<script setup>defineProps({ message: String }); defineEmits(['retry'])</script>
<template>
  <div class="flex flex-wrap items-center justify-between gap-3 border border-rd bg-rd/10 p-4 text-sm" role="alert">
    <span>{{ message }}</span><button class="btn-ghost !py-2" @click="$emit('retry')">Réessayer</button>
  </div>
</template>
