<script setup>
import { reactive, computed } from 'vue'
const props = defineProps({ loading: Boolean, initial: Object })
const emit = defineEmits(['submit'])
const f = reactive({ description: props.initial?.description || '', pays: props.initial?.pays || 'Bénin', budget: props.initial?.budget || 2000000 })
const ok = computed(() => f.description.trim().length >= 20 && f.budget >= 0)
</script>
<template>
  <form class="space-y-5" @submit.prevent="ok && emit('submit', { ...f, description: f.description.trim() })">
    <div><label class="label" for="d">Décrivez votre idée</label>
      <textarea id="d" v-model="f.description" rows="5" maxlength="2000" class="input" placeholder="Ex. : une poubelle intelligente qui prévient la mairie quand elle est pleine…" />
      <p class="mt-1 text-xs" :class="f.description.trim().length < 20 ? 'text-rd' : 'text-mu'">{{ f.description.trim().length }} / 20 caractères minimum</p></div>
    <div class="grid gap-4 sm:grid-cols-2">
      <div><label class="label" for="p">Pays</label><input id="p" v-model="f.pays" class="input" /></div>
      <div><label class="label" for="b">Budget (F CFA)</label><input id="b" v-model.number="f.budget" type="number" min="0" step="50000" class="input" /></div>
    </div>
    <button class="btn w-full sm:w-auto" :disabled="!ok || loading">{{ loading ? 'Analyse en cours…' : 'Analyser l’idée' }}</button>
  </form>
</template>
