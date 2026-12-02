<script setup>
import { ref, watch, computed, onMounted } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { useDebounceFn } from '@vueuse/core'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import DynamicField from '../components/DynamicField.vue'
import QualityField from '../components/QualityField.vue'
import PriceField from '../components/PriceField.vue'
import PopulationPanel from '../components/PopulationPanel.vue'
import LiveScoreBar from '../components/LiveScoreBar.vue'
import Spinner from '../components/Spinner.vue'
import ErrorBox from '../components/ErrorBox.vue'
const s = useProjet(), router = useRouter()
const loading = ref(false), computing = ref(false), launching = ref(false), err = ref(''), live = ref({})
const ctx = computed(() => ({ score_nouveaute: s.originalite?.score_nouveaute ?? 50, nb_solutions: s.originalite?.solutions_identiques?.nombre ?? 0, budget: s.budget }))
const popTypes = computed(() => s.population?.clients_types || s.profil.clients_types)
const payload = () => ({ domaine: s.domaine, variante_id: s.variante.id, parametres: s.parametres, cout_unitaire: s.variante.cout_unitaire,
  client_type: { id: s.client_type.id }, contexte_idee: ctx.value, population_id: s.population?.id })
async function load() {
  loading.value = true; err.value = ''
  try {
    if (!s.profil || s.profil.domaine !== s.domaine) { s.profil = await api.profile(s.domaine); s.client_type = s.profil.clients_types[0]; s.parametres_variante = null }
    if (s.parametres_variante !== s.variante.id) {   // nouvelle variante : le prix repart du coût unitaire + bénéfice par défaut
      s.parametres = Object.fromEntries(s.profil.parametres.map((p) => [p.id, p.champ === 'prix_marge' ? s.variante.cout_unitaire + p.marge_defaut : p.defaut]))
      s.parametres_variante = s.variante.id
    }
    await preview()
  } catch (e) { err.value = errMsg(e) } finally { loading.value = false }
}
async function preview() {
  if (!s.profil) return
  computing.value = true
  try { live.value = await api.preview(payload()) } catch (e) { err.value = errMsg(e) } finally { computing.value = false }
}
const debounced = useDebounceFn(preview, 300)
watch(() => s.population, () => { s.client_type = popTypes.value[0] })
watch(() => [s.parametres, s.client_type, s.population], debounced, { deep: true })
async function lancer() {
  launching.value = true; err.value = ''
  try { s.simulation_id = (await api.simulate({ projet_id: s.projet_id, ...payload() })).simulation_id; s.resultat = null; router.push('/simulation') }
  catch (e) { err.value = errMsg(e) } finally { launching.value = false }
}
onMounted(load)
</script>
<template>
  <h1 class="h1 mb-2">Paramètres du test</h1><p class="mb-8 text-mu">Variante {{ s.variante.id }} · {{ s.variante.nom }}. Le score bouge en direct.</p>
  <Spinner v-if="loading">Chargement du profil…</Spinner>
  <ErrorBox v-if="err" :message="err" @retry="load" />
  <div v-if="s.profil" class="grid gap-8 lg:grid-cols-[1fr_320px]">
    <div class="space-y-6">
      <div class="card space-y-7">
        <template v-for="p in s.profil.parametres" :key="p.id">
          <QualityField v-if="p.champ === 'niveaux'" :p="p" v-model="s.parametres[p.id]" />
          <PriceField v-else-if="p.champ === 'prix_marge'" :p="p" v-model="s.parametres[p.id]" :cout="s.variante.cout_unitaire" :variante="s.variante.id" />
          <DynamicField v-else :p="p" v-model="s.parametres[p.id]" />
        </template>
      </div>
      <PopulationPanel :types="popTypes" v-model:client="s.client_type" v-model:population="s.population" />
    </div>
    <aside class="space-y-4 lg:sticky lg:top-24 lg:self-start">
      <RouterLink to="/originalite" class="card block !p-3 text-xs transition hover:border-rd"><span class="label !mb-0">Score d’innovation</span><b class="text-lg text-rd">{{ ctx.score_nouveaute }}</b><span class="text-mu"> / 100 · {{ ctx.nb_solutions }} solution(s) existante(s)</span></RouterLink>
      <LiveScoreBar :score="live.score" :verdict="live.verdict" :benefice="live.benefice" :loading="computing" />
      <button class="btn w-full" :disabled="launching" @click="lancer">{{ launching ? 'Lancement…' : 'Lancer la simulation' }}</button>
      <button class="btn-ghost w-full" @click="router.push('/variantes')">← Retour</button>
    </aside>
  </div>
</template>
