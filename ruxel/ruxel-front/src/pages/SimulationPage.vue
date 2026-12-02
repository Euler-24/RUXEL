<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useIntervalFn } from '@vueuse/core'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import ProgressRing from '../components/ProgressRing.vue'
import ErrorBox from '../components/ErrorBox.vue'
const s = useProjet(), router = useRouter()
const st = ref({ progression: 0, etapes: [], clients_simules: 0, achats: 0 }), err = ref(''), t0 = ref(Date.now())
const { pause, resume } = useIntervalFn(async () => {
  if (Date.now() - t0.value > 60000) return fail('La simulation prend trop de temps.')
  try {
    st.value = await api.simulation(s.simulation_id)
    if (st.value.statut === 'erreur') return fail('La simulation a échoué.')
    if (st.value.statut === 'termine') { pause(); s.resultat = await api.resultat(s.simulation_id); router.replace('/resultats') }
  } catch (e) { fail(errMsg(e)) }
}, 1000, { immediate: false })
function fail(m) { pause(); err.value = m }
function retry() { err.value = ''; t0.value = Date.now(); resume() }
onMounted(resume)
</script>
<template>
  <h1 class="h1 mb-8">Simulation en cours</h1>
  <ErrorBox v-if="err" :message="err" @retry="retry" />
  <div v-else class="grid items-center gap-8 md:grid-cols-[220px_1fr]">
    <ProgressRing :value="st.progression" />
    <div class="space-y-6">
      <div class="grid grid-cols-2 gap-3"><div class="card"><div class="label">Clients simulés</div><div class="text-3xl font-bold">{{ st.clients_simules.toLocaleString('fr-FR') }}</div></div>
        <div class="card"><div class="label">Achats</div><div class="text-3xl font-bold text-rd">{{ st.achats.toLocaleString('fr-FR') }}</div></div></div>
      <ul class="space-y-2 text-sm"><li v-for="e in st.etapes" :key="e.nom" class="flex items-center gap-3" :class="e.fait ? 'text-tx' : 'text-mu'"><span :class="e.fait ? 'text-rd' : ''">{{ e.fait ? '■' : '□' }}</span>{{ e.nom }}</li></ul>
    </div>
  </div>
</template>
