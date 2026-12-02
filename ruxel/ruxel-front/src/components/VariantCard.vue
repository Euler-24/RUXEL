<script setup>
import ConfidenceTag from './ConfidenceTag.vue'
defineProps({ v: Object, selected: Boolean, labelComposants: { type: String, default: 'Composants' } })
defineEmits(['select', 'edit'])
</script>
<template>
  <div class="card flex flex-col gap-3 transition" :class="selected ? '!border-rd' : 'hover:border-mu'">
    <div class="flex items-start justify-between"><div><span class="text-rd font-bold">{{ v.id }}</span> <span class="font-bold">{{ v.nom }}</span></div><ConfidenceTag :level="v.confiance" /></div>
    <div class="grid grid-cols-2 gap-3"><div><span class="label">Coût de conception</span><span class="text-lg font-bold">{{ v.cout_conception.toLocaleString('fr-FR') }} F</span></div>
      <div><span class="label">Coût unitaire</span><span class="text-lg font-bold">{{ v.cout_unitaire.toLocaleString('fr-FR') }} F</span></div></div>
    <div><span class="label">{{ labelComposants }}</span><ul class="space-y-1 text-sm text-mu"><li v-for="c in v.composants" :key="c">— {{ c }}</li></ul></div>
    <div class="mt-auto flex gap-2 pt-2"><button class="btn flex-1 !py-2" @click="$emit('select')">{{ selected ? 'Choisie ✓' : 'Choisir' }}</button><button class="btn-ghost !py-2" @click="$emit('edit')">Corriger</button></div>
  </div>
</template>
