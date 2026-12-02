<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import VariantCard from '../components/VariantCard.vue'
import EditVariantModal from '../components/EditVariantModal.vue'
import Spinner from '../components/Spinner.vue'
import ErrorBox from '../components/ErrorBox.vue'
const s = useProjet(), router = useRouter()
const loading = ref(false), saving = ref(false), err = ref(''), editing = ref(null)
const LABEL = { produit_physique: 'Matériaux', application: 'Technologies' }
async function load() {
  if (s.variantes.length) return
  loading.value = true; err.value = ''
  try { s.variantes = (await api.variants({ projet_id: s.projet_id })).variantes } catch (e) { err.value = errMsg(e) } finally { loading.value = false }
}
async function save(patch) {
  saving.value = true
  try { const v = await api.patchVariant(editing.value.id, patch)
    s.variantes = s.variantes.map((x) => (x.id === v.id ? v : x)); if (s.variante?.id === v.id) s.variante = v; editing.value = null }
  catch (e) { err.value = errMsg(e) } finally { saving.value = false }
}
onMounted(load)
</script>
<template>
  <h1 class="h1 mb-2">Choisissez une variante</h1><p class="mb-8 text-mu">Comparez les approches. Corrigez une estimation si vous la connaissez mieux.</p>
  <Spinner v-if="loading">Génération des variantes…</Spinner>
  <ErrorBox v-if="err" :message="err" @retry="load" />
  <div class="grid gap-4 md:grid-cols-3">
    <VariantCard v-for="v in s.variantes" :key="v.id" :v="v" :selected="s.variante?.id === v.id" :label-composants="LABEL[s.domaine] || 'Composants'" @select="s.variante = v" @edit="editing = v" />
  </div>
  <div class="mt-8 flex gap-3"><button class="btn-ghost" @click="router.push('/originalite')">← Retour</button><button class="btn" :disabled="!s.variante" @click="router.push('/parametres')">Continuer →</button></div>
  <EditVariantModal v-if="editing" :v="editing" :saving="saving" @save="save" @close="editing = null" />
</template>
