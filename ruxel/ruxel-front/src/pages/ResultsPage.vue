<script setup>
import { useRouter } from 'vue-router'
import { useProjet } from '../stores/projet'
import VerdictBadge from '../components/VerdictBadge.vue'
import ScoreGauge from '../components/ScoreGauge.vue'
import MetricGrid from '../components/MetricGrid.vue'
import ClientTypeBars from '../components/ClientTypeBars.vue'
const s = useProjet(), router = useRouter(), r = s.resultat
</script>
<template>
  <div class="space-y-8">
    <div class="card flex flex-wrap items-center gap-6">
      <ScoreGauge :value="r.score" label="score" />
      <div class="flex-1 space-y-3"><VerdictBadge :verdict="r.verdict" />
        <ul class="space-y-1 text-sm"><li v-for="x in r.raisons" :key="x">— {{ x }}</li></ul>
        <p class="text-[11px] text-mu">Go à partir de 65 · Pivot de 40 à 64 · Stop en dessous.</p></div>
    </div>
    <div class="flex flex-wrap gap-2"><span class="tag">Innovation {{ r.innovation }} / 100</span><span class="tag" :class="r.confiance_population === 'moyenne' ? '' : '!border-rd !text-rd'">Données clients : confiance {{ r.confiance_population }}</span></div>
    <MetricGrid :r="r" />
    <p v-if="r.demande > r.produits" class="border-l-2 border-rd bg-p1 p-3 text-sm">La demande estimée ({{ r.demande }}) dépasse la production ({{ r.produits }}) : des ventes seraient perdues.</p>
    <p v-else-if="r.demande < r.produits" class="border-l-2 border-rd bg-p1 p-3 text-sm">Seulement {{ r.demande }} ventes estimées pour {{ r.produits }} produits réalisés : {{ r.produits - r.demande }} resteraient invendus, mais leur coût de fabrication est payé.</p>
    <p class="text-xs text-mu">⚠ Coûts estimés et clients simulés : à vérifier avant toute décision financière.</p>
    <div class="grid gap-6 md:grid-cols-2">
      <section class="card"><h2 class="label">Score par client type</h2><ClientTypeBars :items="r.par_client_type" /></section>
      <section class="card"><h2 class="label">Risques</h2><ul class="space-y-2 text-sm"><li v-for="x in r.risques" :key="x" class="flex gap-2"><span class="text-rd">▲</span>{{ x }}</li></ul></section>
    </div>
    <section class="card overflow-x-auto"><h2 class="label">Hypothèses</h2>
      <table class="w-full text-left text-sm"><tbody><tr v-for="h in r.hypotheses" :key="h.nom" class="border-t border-ln"><td class="py-2 text-mu">{{ h.nom }}</td><td class="py-2 font-bold">{{ h.valeur }}</td><td class="py-2 text-right"><span class="tag">Confiance {{ h.confiance }}</span></td></tr></tbody></table></section>
    <section v-if="r.verdict !== 'go'" class="card"><h2 class="label">Pistes d’amélioration</h2>
      <div class="grid gap-3 sm:grid-cols-2"><div v-for="p in r.pistes" :key="p.changement" class="flex items-center justify-between border border-ln p-3"><span>{{ p.changement }}</span><b class="text-rd">→ {{ p.score }}</b></div></div></section>
    <div class="flex flex-wrap gap-3"><button class="btn-ghost" @click="router.push('/parametres')">↺ Relancer</button><button class="btn-ghost" @click="router.push('/3d')">Voir en 3D</button><button class="btn" @click="router.push('/investisseur')">Dossier investisseur →</button></div>
  </div>
</template>
