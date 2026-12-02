<script setup>
defineProps({ types: Array, modelValue: Object })
defineEmits(['update:modelValue'])
</script>
<template>
  <div class="space-y-3">
    <div class="flex flex-wrap gap-2"><button v-for="c in types" :key="c.id" type="button" class="border px-3 py-2 text-xs uppercase tracking-wider transition"
      :class="modelValue?.id === c.id ? 'border-rd bg-rd text-tx' : 'border-ln text-mu hover:border-mu'" @click="$emit('update:modelValue', c)">{{ c.nom }}</button></div>
    <div v-if="modelValue" class="grid grid-cols-3 gap-3 text-center">
      <div class="card !p-3"><div class="text-xl font-bold">{{ modelValue.sensibilite_prix }}</div><div class="text-[10px] uppercase text-mu">Sens. prix</div></div>
      <div class="card !p-3"><div class="text-xl font-bold">{{ modelValue.exigence }}</div><div class="text-[10px] uppercase text-mu">Exigence</div></div>
      <div class="card !p-3"><div class="text-xl font-bold">{{ modelValue.usage_semaine }}</div><div class="text-[10px] uppercase text-mu">Usage / sem.</div></div>
    </div>
  </div>
</template>
