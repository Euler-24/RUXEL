<script setup>
import { ref } from 'vue'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import ClientTypePanel from './ClientTypePanel.vue'
defineProps({ types: Array, client: Object, population: Object })
const emit = defineEmits(['update:client', 'update:population'])
const s = useProjet(), err = ref(''), busy = ref(false)
async function charger(e) {
  err.value = ''; const f = e.target.files[0]; if (!f) return
  busy.value = true
  try { emit('update:population', await api.population({ projet_id: s.projet_id, nom_fichier: f.name, contenu: await f.text() })) }
  catch (x) { err.value = errMsg(x) } finally { busy.value = false; e.target.value = '' }
}
</script>
<template>
  <div class="space-y-4">
    <ClientTypePanel :types="types" :model-value="client" @update:model-value="emit('update:client', $event)" />
    <div class="card space-y-3 text-sm">
      <div class="flex flex-wrap items-center justify-between gap-2"><span class="label !mb-0">Comportement des utilisateurs</span>
        <span class="tag" :class="population?.confiance === 'moyenne' ? '' : '!border-rd !text-rd'">Confiance {{ population?.confiance || 'basse' }}</span></div>
      <p v-if="!population" class="text-mu">Base de clients <b class="text-tx">fictive</b>, générée par un modèle mathématique (extrapolation). Vous avez vos propres données ? Importez-les.</p>
      <p v-else class="text-mu">Données fournies : <b class="text-tx">{{ population.nom }}</b> · {{ population.n }} clients · {{ population.segments || 'aucun' }} segment(s) · {{ population.colonnes.length }} colonnes</p>
      <div class="flex flex-wrap gap-2"><label class="btn-ghost cursor-pointer !py-2">{{ busy ? 'Lecture…' : 'Importer JSON / CSV' }}<input type="file" accept=".json,.csv,text/csv,application/json" class="hidden" @change="charger" /></label>
        <button v-if="population" class="btn-ghost !py-2" @click="emit('update:population', null)">Revenir à la base fictive</button></div>
      <ul v-if="population?.avertissements?.length" class="space-y-1 text-xs text-mu"><li v-for="a in population.avertissements" :key="a">⚠ {{ a }}</li></ul>
      <p v-if="err" class="text-rd">{{ err }}</p>
    </div>
  </div>
</template>
