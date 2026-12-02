<script setup>
import { reactive } from 'vue'
const props = defineProps({ v: Object, saving: Boolean })
const emit = defineEmits(['save', 'close'])
const f = reactive({ cout_conception: props.v.cout_conception, cout_unitaire: props.v.cout_unitaire, composants: props.v.composants.join(', ') })
const save = () => emit('save', { cout_conception: Number(f.cout_conception), cout_unitaire: Number(f.cout_unitaire), composants: f.composants.split(',').map((s) => s.trim()).filter(Boolean) })
</script>
<template>
  <div class="fixed inset-0 z-30 flex items-center justify-center bg-black/80 p-4" @click.self="$emit('close')">
    <form class="card w-full max-w-md space-y-4" @submit.prevent="save">
      <h3 class="font-bold">Corriger la variante {{ v.id }}</h3>
      <div><label class="label">Coût de conception (F)</label><input v-model.number="f.cout_conception" type="number" min="0" class="input" /></div>
      <div><label class="label">Coût unitaire (F)</label><input v-model.number="f.cout_unitaire" type="number" min="0" class="input" /></div>
      <div><label class="label">Composants (séparés par des virgules)</label><input v-model="f.composants" class="input" /></div>
      <div class="flex gap-2"><button class="btn" :disabled="saving">Enregistrer</button><button type="button" class="btn-ghost" @click="$emit('close')">Annuler</button></div>
    </form>
  </div>
</template>
