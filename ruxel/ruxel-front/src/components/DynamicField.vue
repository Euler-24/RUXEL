<script setup>
const props = defineProps({ p: Object, modelValue: [Number, String] })
const emit = defineEmits(['update:modelValue'])
const fmt = (v) => Number(v).toLocaleString('fr-FR')
</script>
<template>
  <div>
    <div class="mb-1.5 flex justify-between text-sm"><span class="label !mb-0">{{ p.nom }}</span>
      <span v-if="p.champ === 'curseur'" class="font-bold text-rd">{{ fmt(modelValue) }} {{ p.unite }}</span></div>
    <input v-if="p.champ === 'curseur'" type="range" :min="p.min" :max="p.max" :step="(p.max - p.min) / 100" :value="modelValue" @input="emit('update:modelValue', +$event.target.value)" />
    <select v-else-if="p.champ === 'liste'" class="input" :value="modelValue" @change="emit('update:modelValue', $event.target.value)"><option v-for="o in p.options" :key="o">{{ o }}</option></select>
    <input v-else class="input" :value="modelValue" @input="emit('update:modelValue', $event.target.value)" />
  </div>
</template>
