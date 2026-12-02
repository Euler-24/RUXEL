<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api/client'
import ConfidenceTag from './ConfidenceTag.vue'
const props = defineProps({ detection: Object, domaine: String })
const emit = defineEmits(['update:domaine'])
const list = ref([])
onMounted(async () => { try { list.value = (await api.profiles()).profils } catch {} })
</script>
<template>
  <div class="card space-y-4">
    <div class="flex flex-wrap items-center gap-2"><span class="tag !border-rd !text-rd">Domaine détecté</span><ConfidenceTag :level="detection.confiance_domaine" /></div>
    <div class="grid gap-4 sm:grid-cols-2">
      <div><span class="label">Catégorie</span>{{ detection.categorie }}</div>
      <div><span class="label">Contexte</span>{{ detection.contexte }}</div>
      <div><span class="label">Cible probable</span>{{ detection.cible_probable?.join(', ') }}</div>
      <div><label class="label" for="dom">Corriger le domaine</label>
        <select id="dom" class="input" :value="domaine" @change="emit('update:domaine', $event.target.value)">
          <option v-for="p in list" :key="p.domaine" :value="p.domaine">{{ p.nom }}</option></select></div>
    </div>
  </div>
</template>
