<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errMsg } from '../api/client'
import { useProjet } from '../stores/projet'
import IdeaForm from '../components/IdeaForm.vue'
import DetectionCard from '../components/DetectionCard.vue'
import ErrorBox from '../components/ErrorBox.vue'
const s = useProjet(), router = useRouter()
const loading = ref(false), err = ref(''), last = ref(null)
async function analyse(input) {
  last.value = input; loading.value = true; err.value = ''
  try { s.setAnalyse(input, await api.analyze(input)) } catch (e) { err.value = errMsg(e) } finally { loading.value = false }
}
</script>
<template>
  <h1 class="h1 mb-2">Décrivez votre idée</h1><p class="mb-8 text-mu">En quelques phrases : quoi, pour qui, où.</p>
  <div class="space-y-6">
    <IdeaForm :loading="loading" :initial="s" @submit="analyse" />
    <ErrorBox v-if="err" :message="err" @retry="analyse(last)" />
    <template v-if="s.detection">
      <DetectionCard :detection="s.detection" v-model:domaine="s.domaine" />
      <button class="btn" @click="router.push('/originalite')">Continuer →</button>
    </template>
  </div>
</template>
