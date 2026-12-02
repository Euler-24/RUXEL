<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import ScoreGauge from '../components/ScoreGauge.vue'
import InnovationBreakdown from '../components/InnovationBreakdown.vue'
import BaremeTable from '../components/BaremeTable.vue'
import Spinner from '../components/Spinner.vue'
import ErrorBox from '../components/ErrorBox.vue'
const s = useProjet(), router = useRouter()
const loading = ref(false), err = ref('')
async function load() {
  if (s.originalite) return
  loading.value = true; err.value = ''
  try { s.originalite = await api.originality({ projet_id: s.projet_id }) } catch (e) { err.value = errMsg(e) } finally { loading.value = false }
}
onMounted(load)
</script>
<template>
  <h1 class="h1 mb-8">Score d’innovation</h1>
  <Spinner v-if="loading">Recherche de solutions existantes…</Spinner>
  <ErrorBox v-else-if="err" :message="err" @retry="load" />
  <div v-else-if="s.originalite" class="space-y-6">
    <div class="card flex flex-wrap items-center gap-6">
      <ScoreGauge :value="s.originalite.score_nouveaute" label="innovation" />
      <div class="max-w-sm space-y-2 text-sm text-mu"><span class="tag !border-rd !text-rd">Estimation</span>
        <p>{{ s.originalite.solutions_identiques.points }} + {{ s.originalite.differenciation.points }} = <b class="text-tx">{{ s.originalite.score_nouveaute }} / 100</b></p>
        <p>Ce score est une estimation, pas une recherche officielle de brevets.</p></div>
    </div>
    <InnovationBreakdown :data="s.originalite" />
    <BaremeTable />
    <div class="border-l-2 border-rd bg-p1 p-4 text-sm">{{ s.originalite.conseil }}</div>
    <div class="flex gap-3"><button class="btn-ghost" @click="router.push('/idee')">← Retour</button><button class="btn" @click="router.push('/variantes')">Continuer →</button></div>
  </div>
</template>
