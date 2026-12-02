<script setup>
import { computed } from 'vue'
const props = defineProps({ p: Object, modelValue: Number, cout: Number, variante: String })
const emit = defineEmits(['update:modelValue'])
const benef = computed(() => Math.max(0, Math.round(props.modelValue - props.cout)))
const bmax = computed(() => Math.max(100000, props.cout * 3))
const marge = computed(() => (props.modelValue ? Math.round((benef.value / props.modelValue) * 100) : 0))
const setBenef = (b) => emit('update:modelValue', props.cout + Math.max(0, Number(b) || 0))
const setPrix = (v) => emit('update:modelValue', Math.max(props.cout, Number(v) || 0))
const fmt = (v) => Math.round(v).toLocaleString('fr-FR')
</script>
<template>
  <div class="space-y-3">
    <span class="label !mb-0">{{ p.nom }} = coût unitaire + bénéfice</span>
    <div class="grid grid-cols-3 gap-3 text-center">
      <div class="card !p-3"><div class="text-[10px] uppercase text-mu">Coût unitaire<br />(variante {{ variante }})</div><div class="mt-1 font-bold">{{ fmt(cout) }} F</div></div>
      <div class="card !p-3"><div class="text-[10px] uppercase text-mu">Bénéfice / unité<br />({{ marge }} %)</div><div class="mt-1 font-bold text-rd">+ {{ fmt(benef) }} F</div></div>
      <div class="card !p-3 !border-rd"><div class="text-[10px] uppercase text-mu">Prix de vente<br />&nbsp;</div><div class="mt-1 font-bold">{{ fmt(modelValue) }} F</div></div>
    </div>
    <input type="range" min="0" :max="bmax" :step="bmax / 100" :value="benef" @input="setBenef($event.target.value)" aria-label="Bénéfice par unité" />
    <div><label class="label">Ou fixer directement le prix (F)</label><input class="input" type="number" :min="cout" :value="Math.round(modelValue)" @change="setPrix($event.target.value)" /></div>
  </div>
</template>
