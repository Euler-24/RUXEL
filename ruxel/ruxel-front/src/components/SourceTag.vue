<script setup>defineProps({ source: String })</script>
<template>
  <span class="inline-block border px-2 py-0.5 text-[10px] uppercase tracking-wider"
    :class="source === 'terrain' ? 'border-rd bg-rd text-tx' : source === 'exemple' ? 'border-rd text-rd' : 'border-ln text-mu'">
    {{ source === 'terrain' ? 'Terrain' : source === 'exemple' ? 'Exemple fictif' : 'Simulé' }}</span>
</template>
