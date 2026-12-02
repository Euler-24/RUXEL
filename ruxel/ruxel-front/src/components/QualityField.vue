<script setup>
import { computed } from 'vue'
import { QUALITE, niveauQualite } from '../config/baremes'
const props = defineProps({ p: Object, modelValue: Number })
const emit = defineEmits(['update:modelValue'])
const niv = computed(() => niveauQualite(props.modelValue))
</script>
<template>
  <div>
    <div class="mb-1.5 flex justify-between text-sm"><span class="label !mb-0">{{ p.nom }}</span><span class="font-bold text-rd">{{ Math.round(modelValue) }} / 100</span></div>
    <div class="grid grid-cols-3 gap-px bg-ln"><button v-for="b in QUALITE" :key="b.id" type="button" class="py-2 text-xs uppercase tracking-wider transition"
      :class="niv.id === b.id ? 'bg-rd text-tx' : 'bg-p2 text-mu hover:text-tx'" @click="emit('update:modelValue', b.defaut)">{{ b.nom }}<br /><span class="text-[10px] opacity-80">{{ b.min }}–{{ b.max }}</span></button></div>
    <input class="mt-3" type="range" :min="niv.min" :max="niv.max" step="1" :value="modelValue" @input="emit('update:modelValue', +$event.target.value)" />
  </div>
</template>
