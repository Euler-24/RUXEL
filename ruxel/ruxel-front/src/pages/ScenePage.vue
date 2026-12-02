<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useIntervalFn } from '@vueuse/core'
import { useProjet } from '../stores/projet'
import SceneCanvas from '../components/SceneCanvas.vue'
import ClientTypePanel from '../components/ClientTypePanel.vue'
const s = useProjet(), router = useRouter(), r = s.resultat
const tabs = [['marche', 'Marché'], ['prototype', 'Prototype'], ['utilisation', 'Utilisation']]
const tab = ref('marche'), t = ref(1), counters = ref(null), ct = ref(s.client_type)
const scale = computed(() => { const c = r.par_client_type.find((x) => x.id === ct.value?.id); return c ? c.score / r.score : 1 })
const { pause, resume, isActive } = useIntervalFn(() => { t.value = Math.min(1, +(t.value + 0.02).toFixed(2)); if (t.value >= 1) pause() }, 60, { immediate: false })
const play = () => { t.value = 0; resume() }
const label = computed(() => tab.value === 'marche' ? `Mois ${Math.round(t.value * r.scene.marche.mois)} / ${r.scene.marche.mois}` : `Semaine ${Math.round(t.value * r.scene.utilisation.semaines)} / ${r.scene.utilisation.semaines}`)
</script>
<template>
  <h1 class="h1 mb-6">Vue 3D</h1>
  <div class="mb-4 flex gap-px bg-ln"><button v-for="[k, n] in tabs" :key="k" class="flex-1 py-3 text-xs uppercase tracking-widest transition" :class="tab === k ? 'bg-rd' : 'bg-p1 text-mu hover:text-tx'" @click="tab = k">{{ n }}</button></div>
  <div class="grid gap-4 lg:grid-cols-[1fr_280px]">
    <SceneCanvas :tab="tab" :scene="r.scene" :t="t" :proba-scale="scale" @counters="counters = $event" />
    <aside class="space-y-4">
      <div class="card space-y-3" v-if="tab !== 'prototype'"><div class="label">{{ label }}</div><input type="range" min="0" max="1" step="0.01" v-model.number="t" />
        <button class="btn-ghost w-full !py-2" @click="isActive ? pause() : play()">{{ isActive ? '❚❚ Pause' : '▶ Lancer la frise' }}</button></div>
      <div v-if="tab === 'marche' && counters" class="card space-y-2 text-sm"><div class="flex justify-between"><span class="text-rd">● Achètent</span><b>{{ counters.buy }}</b></div><div class="flex justify-between"><span>● Hésitent</span><b>{{ counters.hes }}</b></div><div class="flex justify-between text-mu"><span>● Passent</span><b>{{ counters.pass }}</b></div></div>
      <div v-if="tab === 'utilisation'" class="card space-y-2 text-sm"><div class="flex justify-between"><span class="text-mu">Usure</span><b>{{ Math.round(r.scene.utilisation.usure_finale * t * 100) }} %</b></div><div class="flex justify-between"><span class="text-mu">Satisfaction</span><b>{{ r.scene.utilisation.satisfaction }}</b></div></div>
      <div v-if="tab === 'prototype'" class="card text-sm"><span class="label">Composant</span>{{ r.scene.prototype.composant }}</div>
      <div><span class="label">Client type</span><ClientTypePanel :types="s.profil.clients_types" v-model="ct" /></div>
    </aside>
  </div>
  <div class="mt-8 flex gap-3"><button class="btn-ghost" @click="router.push('/resultats')">← Résultats</button><button class="btn-ghost" @click="router.push('/')">Nouvelle idée</button><button class="btn" @click="router.push('/investisseur')">Dossier investisseur →</button></div>
</template>
